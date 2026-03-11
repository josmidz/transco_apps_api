from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timezone
from app.modules.core.models.field_translation_keys import DEFAULT_LANGUAGE
from app.modules.core.models.mapping_keys import CollectionKey
from app.modules.core.enums.type_enum import EAccountMovementFlag, EAccountMovementType, OutputDataType
from app.modules.core.services.debug.debug_service import DebugService
from app.modules.expensechain.modules.basic.enums.basic_enum import EExpenseOperationStatusFlag
from app.modules.core.services.cron.distributed_lock_service import DistributedLockService

class ExpenseAccountValidatorService:
    """
    Service to validate pending expense account history entries and update account balances.
    """

    @staticmethod
    async def validate_pending_expense_account_history_entries():
        """
        Finds all pending expense account history entries, updates the corresponding
        expense account balances, and marks the history entries as validated.

        Handles three types of movements:
        - CREDIT: Add money to the account
        - DEBIT: Remove money from the account
        - TRANSFER: Move money from one account to another

        Uses distributed locking to prevent duplicate processing.
        """
        lock_name = "expense_account_validator_lock"

        # Try to acquire distributed lock
        lock_acquired = await DistributedLockService.acquire_lock(
            lock_name=lock_name,
            timeout_seconds=60,  # 10 minutes timeout
        )

        if not lock_acquired:
            DebugService.app_debug_print(
                "Could not acquire lock for expense account validation. Another process is likely running.",
                True
            )
            return {
                "status": "skipped",
                "message": "Another validation process is already running",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

        try:
            DebugService.app_debug_print("Acquired lock for expense account validation", True)
            from app.modules.core.services.generic.generic_services import GenericService
            generic_service = GenericService(DEFAULT_LANGUAGE)

            # Find all pending history entries
            filter_query = {
                "account_movement_flag": EAccountMovementFlag.PENDING.value,
                "soft_deleted_at": None
            }

            DebugService.app_debug_print(f"Finding pending expense account history entries with filter: {filter_query}", True)

            paid_expenses = await generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                output_data_type=OutputDataType.DEFAULT,
                all_data=False,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter__status": EExpenseOperationStatusFlag.PAID,
                },
            )

            DebugService.app_debug_print(f"Found {len(paid_expenses)} paid expense entries", True)
            for pexpense in paid_expenses:
                expense_account = await generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language=DEFAULT_LANGUAGE,
                    query={
                        "filter___id": pexpense['ops_expense_account_id'],
                    },
                )
                if not expense_account:
                    continue
                expense_account_currency = await generic_service.fetch_one_from_collection(
                    collection_key=CollectionKey.REF_CURRENCY,
                    output_data_type=OutputDataType.DEFAULT,
                    accept_language=DEFAULT_LANGUAGE,
                    query={
                        "filter___id": expense_account['ref_currency_id'],
                    },
                )
                if not expense_account_currency:
                    continue
                
                exchange_rate = 1.0  # Default exchange rate (1:1)
                # Check if currency exchange is needed
                source_currency_id = pexpense.get("ref_currency_id")
                dest_currency_id = expense_account_currency.get("id")
                if expense_account_currency['id'] != pexpense['ref_currency_id']:
                    # currency convertion
                    
                    exchange = await generic_service.fetch_one_from_collection(
                        collection_key=CollectionKey.CFG_CURRENCY_EXCHANGE,
                        output_data_type=OutputDataType.DEFAULT,
                        accept_language=DEFAULT_LANGUAGE,
                        query={
                            "filter__targeted_currency_id": dest_currency_id,
                            "filter__base_currency_id": source_currency_id,
                            "filter__is_activated": True,
                            "filter__sys_organization_id": pexpense["sys_organization_id"]
                        },
                    )

                    if exchange: #
                        exchange_rate = exchange.get("value", 1.0)
                        exchange_rate = float(exchange_rate)
                        source_amount = pexpense["total_amount"]
                        dest_amount = source_amount * exchange_rate
                        await generic_service.add_data_to_collection(
                            collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY,
                            data={
                                "account_movement_flag": EAccountMovementFlag.PENDING.value,
                                "linked_operation_id": pexpense['id'],
                                "linked_operation_model": CollectionKey.OPS_EXPENSE_OPERATION.value,
                                "ops_expense_account_id":pexpense["ops_expense_account_id"],
                                "account_movement_type":EAccountMovementType.DEBIT.value,
                                "amount":dest_amount,
                                "ref_currency_id":expense_account_currency['id'],
                                "sys_organization_id":pexpense["sys_organization_id"],
                            }
                        )
                        #TODO:  UPDATE OPERATION TO COMPLETED
                        await generic_service.update_data_in_collection(
                            collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                            item_id=pexpense['id'],
                            data={
                                "status": EExpenseOperationStatusFlag.COMPLETED.value,
                                "exchange_rate": exchange_rate,
                                "converted_amount": dest_amount,
                                "dest_currency_id": dest_currency_id,
                            }
                        )
                    
                else :
                    # TODO: CREATE A NEW HISTORY
                    #TODO:  UPDATE OPERATION TO COMPLETED
                    await generic_service.update_data_in_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_OPERATION,
                        item_id=pexpense['id'],
                        data={
                            "status": EExpenseOperationStatusFlag.COMPLETED.value,
                            "exchange_rate": exchange_rate,
                            "converted_amount": pexpense["total_amount"],
                            "dest_currency_id": dest_currency_id,
                        }
                    )
                    await generic_service.add_data_to_collection(
                        collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY,
                        data={
                            "account_movement_flag": EAccountMovementFlag.PENDING.value,
                            "linked_operation_id": pexpense['id'],
                            "linked_operation_model": CollectionKey.OPS_EXPENSE_OPERATION.value,
                            "ops_expense_account_id":pexpense["ops_expense_account_id"],
                            "account_movement_type":EAccountMovementType.DEBIT.value,
                            "amount":pexpense["total_amount"],
                            "ref_currency_id":pexpense["ref_currency_id"],
                            "sys_organization_id":pexpense["sys_organization_id"],
                        }
                    )
            pending_entries = await generic_service.fetch_data_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY,
                output_data_type=OutputDataType.DEFAULT,
                all_data=False,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter__account_movement_flag": EAccountMovementFlag.PENDING,
                },
            )

            DebugService.app_debug_print(f"Found {len(pending_entries)} pending expense account history entries", True)

            # Separate transfer entries from regular entries
            transfer_entries = []
            regular_entries = []

            for entry in pending_entries:
                if entry.get("account_movement_type") == EAccountMovementType.TRANSFER_IN:
                    transfer_entries.append(entry)
                else:
                    regular_entries.append(entry)

            # Process transfer entries first
            for entry in transfer_entries:
                await ExpenseAccountValidatorService._process_transfer_entry(entry)

            # Group regular entries by expense account ID for batch processing
            account_entries: Dict[str, List[Dict[str, Any]]] = {}

            for entry in regular_entries:
                DebugService.app_debug_print(f"Processing regular entry: {entry}", True)
                account_id = str(entry.get("ops_expense_account_id"))
                if account_id:
                    if account_id not in account_entries:
                        account_entries[account_id] = []
                    account_entries[account_id].append(entry)

            # Process each expense account for regular entries
            for account_id, entries in account_entries.items():
                await ExpenseAccountValidatorService._process_account_entries(account_id, entries)

            return {
                "status": "success",
                "message": f"Processed {len(pending_entries)} pending expense account history entries ({len(transfer_entries)} transfers, {len(regular_entries)} regular movements)",
                "processed_count": len(pending_entries),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

        except Exception as e:
            DebugService.app_debug_print(f"Error validating expense account history entries: {e}", True)
            return {
                "status": "error",
                "message": f"Error validating expense account history entries: {e}",
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        finally:
            # Always release the lock
            try:
                await DistributedLockService.release_lock(lock_name)
                DebugService.app_debug_print("Released lock for expense account validation", True)
            except Exception as e:
                DebugService.app_debug_print(f"Error releasing lock: {e}", True)

    @staticmethod
    async def _process_transfer_entry(entry: Dict[str, Any]):
        """
        Process a transfer entry between two expense accounts.

        For transfers, we need to:
        1. Debit the source account (transfer_from_expense_account_id)
        2. Credit the destination account (ops_expense_account_id)
        3. Handle currency exchange if the accounts have different currencies

        Args:
            entry: The transfer entry to process
        """
        try:
            from app.modules.core.services.generic.generic_services import GenericService
            generic_service = GenericService(DEFAULT_LANGUAGE)

            entry_id = str(entry.get("id"))
            amount = float(entry.get("amount", 0))
            source_account_id = str(entry.get("transfer_from_expense_account_id", ""))
            dest_account_id = str(entry.get("ops_expense_account_id", ""))

            if not source_account_id or not dest_account_id:
                DebugService.app_debug_print(
                    f"Invalid transfer entry {entry_id}: Missing source or destination account ID", True
                )
                return

            # Get source and destination accounts
            source_account = await generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": source_account_id,
                },
            )

            dest_account = await generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id": dest_account_id,
                },
            )

            if not source_account or not dest_account:
                DebugService.app_debug_print(
                    f"Invalid transfer entry {entry_id}: Source or destination account not found", True
                )
                return

            # Check if currency exchange is needed
            source_currency_id = source_account.get("ref_currency_id")
            dest_currency_id = dest_account.get("ref_currency_id")
            exchange_rate = 1.0  # Default exchange rate (1:1)

            if source_currency_id != dest_currency_id:
                # Need to perform currency exchange
                DebugService.app_debug_print(
                    f"Currency exchange needed for transfer {entry_id}: {source_currency_id} -> {dest_currency_id}", True
                )

                # Try to get the exchange rate from the database or a service
                try:
                    # Check if there's an exchange rate field in the entry
                    if "exchange_rate" in entry and entry.get("exchange_rate"):
                        exchange_rate = float(entry.get("exchange_rate"))
                    else:
                        # Look up the exchange rate from a currency exchange collection or service
                        # This is a placeholder - implement your actual exchange rate lookup logic here
                        exchange_rate_data = await generic_service.fetch_one_from_collection(
                            collection_key=CollectionKey.CFG_CURRENCY_EXCHANGE,
                            output_data_type=OutputDataType.DEFAULT,
                            accept_language=DEFAULT_LANGUAGE,
                            query={
                                "filter__targeted_currency_id": dest_currency_id,
                                "filter__base_currency_id": source_currency_id,
                                "filter__is_activated": True,
                                "filter__sys_organization_id": entry.get("sys_organization_id")
                            },
                        )

                        if exchange_rate_data:
                            exchange_rate = float(exchange_rate_data.get("value", 1.0))
                        else:
                            DebugService.app_debug_print(
                                f"Warning: No exchange rate found for {source_currency_id} -> {dest_currency_id}, using 1:1", True
                            )
                except Exception as e:
                    DebugService.app_debug_print(
                        f"Error getting exchange rate for transfer {entry_id}: {e}", True
                    )
                    # Continue with default exchange rate

            # Calculate the amount to debit from source and credit to destination
            source_amount = amount
            dest_amount = amount * exchange_rate

            # Store initial balances before any changes
            source_initial_balance = float(source_account.get("balance", 0))
            dest_initial_balance = float(dest_account.get("balance", 0))

            # Update source account (debit)
            source_balance = source_initial_balance - source_amount
            await generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                item_id=source_account_id,
                data={
                    "balance": source_balance,
                    "updated_at": datetime.now(timezone.utc)
                }
            )

            # Update destination account (credit)
            dest_balance = dest_initial_balance + dest_amount
            await generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                item_id=dest_account_id,
                data={
                    "balance": dest_balance,
                    "updated_at": datetime.now(timezone.utc)
                }
            )

            # Update the history entry to mark it as validated (this is the TRANSFER_IN entry)
            update_data = {
                "account_movement_flag": EAccountMovementFlag.VALIDATED.value,
                "solde": dest_balance,  # Set the destination account balance after this transfer
                "initial_solde": dest_initial_balance,  # Set the destination account balance before this transfer
                "updated_at": datetime.now(timezone.utc),
                "exchange_rate": exchange_rate,  # Store the exchange rate used
                "source_amount": source_amount,
                "dest_amount": dest_amount
            }

            await generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY,
                item_id=entry_id,
                data=update_data
            )

            # add transfert out movement to source account
            await generic_service.add_data_to_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY,
                data={
                    "ops_expense_account_id": source_account_id,
                    "account_movement_type": EAccountMovementType.TRANSFER_OUT.value,
                    "account_movement_flag": EAccountMovementFlag.VALIDATED.value,
                    "amount": source_amount,
                    "solde": source_balance,  # Set the source account balance after this transfer
                    "initial_solde": source_initial_balance,  # Set the source account balance before this transfer
                    "ref_currency_id": source_currency_id,
                    "sys_organization_id": source_account.get("sys_organization_id"),
                }
            )

            DebugService.app_debug_print(
                f"Processed transfer {entry_id}: {source_amount} from account {source_account_id} "
                f"(initial: {source_initial_balance}, new: {source_balance}) "
                f"to {dest_amount} in account {dest_account_id} "
                f"(initial: {dest_initial_balance}, new: {dest_balance}) (exchange rate: {exchange_rate})", True
            )

        except Exception as e:
            DebugService.app_debug_print(
                f"Error processing transfer entry {entry.get('id')}: {e}", True
            )
            raise

    @staticmethod
    async def _process_account_entries(
        account_id: str,
        entries: List[Dict[str, Any]],
    ):
        """
        Process all pending entries for a specific expense account.

        Args:
            account_id: The ID of the expense account
            entries: List of pending history entries for this account
        """
        try:
            from app.modules.core.services.generic.generic_services import GenericService
            generic_service = GenericService(DEFAULT_LANGUAGE)
            # Get the current account
            account = await generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter___id":account_id,
                },
            )
            if not account:
                DebugService.app_debug_print(f"Expense account with ID {account_id} not found", True)
                return

            # Get account currency and organization for conversion
            account_currency = account.get("currency", "USD")  # Default to USD if not specified
            account_organization_id = str(account.get("sys_organization_id"))
            current_balance = float(account.get("balance", 0))

            DebugService.app_debug_print(
                f"Processing account {account_id} with currency {account_currency}, organization {account_organization_id}, current balance: {current_balance}",
                True
            )

            # Process each entry
            for entry in entries:
                entry_id = str(entry.get("id"))
                amount = float(entry.get("amount", 0))
                movement_type = entry.get("account_movement_type")
                entry_currency = entry.get("currency", account_currency)  # Default to account currency

                # Store the balance before this transaction for initial_solde
                initial_balance = current_balance

                # Convert amount to account currency if different
                converted_amount = amount
                if entry_currency != account_currency:
                    try:
                        # Use currency conversion service
                        converted_amount = await ExpenseAccountValidatorService._convert_currency(
                            amount=amount,
                            from_currency_id=entry_currency,
                            to_currency_id=account_currency,
                            sys_organization_id=account_organization_id,
                            conversion_date=entry.get("created_at")  # Use transaction date for historical rates
                        )
                        DebugService.app_debug_print(
                            f"Converted {amount} {entry_currency} to {converted_amount} {account_currency}",
                            True
                        )
                    except Exception as e:
                        DebugService.app_debug_print(
                            f"Currency conversion failed for {amount} {entry_currency} to {account_currency}: {str(e)}",
                            True
                        )
                        # Fallback: use original amount (log warning)
                        DebugService.app_debug_print(
                            f"WARNING: Using original amount without conversion for entry {entry_id}",
                            True
                        )
                        converted_amount = amount

                # Update the account balance based on the movement type
                if movement_type == EAccountMovementType.CREDIT:
                    current_balance += converted_amount
                elif movement_type == EAccountMovementType.DEBIT:
                    current_balance -= converted_amount

                DebugService.app_debug_print(
                    f"Entry {entry_id}: {movement_type} {amount} {entry_currency} -> {converted_amount} {account_currency}, Initial balance: {initial_balance}, New balance: {current_balance}",
                    True
                )

                # Update the history entry to mark it as validated and set the current solde
                update_data = {
                    "account_movement_flag": EAccountMovementFlag.VALIDATED.value,
                    "solde": current_balance,  # Set the current balance after this transaction
                    "initial_solde": initial_balance,  # Set the balance before this transaction
                    "updated_at": datetime.now(timezone.utc)
                }

                await generic_service.update_data_in_collection(
                    collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT_HISTORY,
                    item_id=entry_id,
                    data=update_data
                )

                # await history_dao.update({"_id": entry_id}, update_data)

                DebugService.app_debug_print(
                    f"Updated history entry {entry_id} to VALIDATED. "
                    f"Movement type: {movement_type}, Amount: {amount}, Initial solde: {initial_balance}, New solde: {current_balance}", True
                )

            # Update the account balance
            update_data = {
                "balance": current_balance,
                "updated_at": datetime.now(timezone.utc)
            }
            # DebugService.app_debug_print(f" data to update account {update_data} ", True)
            await generic_service.update_data_in_collection(
                collection_key=CollectionKey.OPS_EXPENSE_ACCOUNT,
                item_id=account_id,
                data=update_data
            )

            DebugService.app_debug_print(
                f"Updated expense account {account_id} balance to {current_balance}", True
            )

        except Exception as e:
            DebugService.app_debug_print(
                f"Error processing entries for account {account_id}: {e}", True
            )
            raise

    @staticmethod
    async def _convert_currency(amount: float, from_currency_id: str, to_currency_id: str, sys_organization_id: str, conversion_date=None) -> float:
        """
        Convert amount from one currency to another using organization-specific exchange rates.

        Args:
            amount: The amount to convert
            from_currency_id: Source currency ID
            to_currency_id: Target currency ID
            sys_organization_id: Organization ID for filtering exchange rates
            conversion_date: Date for historical exchange rates (optional)

        Returns:
            Converted amount in target currency

        Raises:
            Exception: If conversion fails
        """
        try:
            from app.modules.core.services.generic.generic_services import GenericService

            generic_service = GenericService(DEFAULT_LANGUAGE)

            # If currencies are the same, no conversion needed
            if from_currency_id == to_currency_id:
                return amount

            # Get exchange rate from organization-specific database
            exchange = await generic_service.fetch_one_from_collection(
                collection_key=CollectionKey.CFG_CURRENCY_EXCHANGE,
                output_data_type=OutputDataType.DEFAULT,
                accept_language=DEFAULT_LANGUAGE,
                query={
                    "filter__targeted_currency_id": to_currency_id,
                    "filter__base_currency_id": from_currency_id,
                    "filter__sys_organization_id": sys_organization_id,
                    "filter__is_activated": True
                },
            )

            if exchange and exchange.get("value"):
                exchange_rate = float(exchange.get("value"))
                converted_amount = amount * exchange_rate
                DebugService.app_debug_print(
                    f"Currency conversion for org {sys_organization_id}: {amount} (ID: {from_currency_id}) * {exchange_rate} = {converted_amount} (ID: {to_currency_id})",
                    True
                )
                return converted_amount
            else:
                # No exchange rate found for this organization
                raise Exception(f"No exchange rate found for organization {sys_organization_id}: {from_currency_id} -> {to_currency_id}")



        except Exception as e:
            DebugService.app_debug_print(
                f"Currency conversion error: {str(e)}",
                True
            )
            raise


