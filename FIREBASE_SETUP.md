# Firebase Admin SDK Setup

This guide explains how to set up Firebase Admin SDK for Google Sign-In authentication in the backend.

## Prerequisites

- Firebase project: `e-blood-bankv1-1`
- Firebase Admin SDK installed (already in `requirements.txt`)

## Setup Instructions

### Option 1: Using Service Account Key (Development - Recommended)

1. **Download Service Account Key from Firebase Console:**
   - Go to [Firebase Console](https://console.firebase.google.com/)
   - Select project: `e-blood-bankv1-1`
   - Go to **Project Settings** (gear icon) → **Service Accounts**
   - Click **"Generate new private key"**
   - Save the JSON file as `firebase-service-account.json`

2. **Place the file in the backend directory:**
   ```bash
   # Place it in the root of eblood_bank_api
   cp /path/to/downloaded/firebase-service-account.json eblood_bank_api/firebase-service-account.json
   ```

3. **Update `.gitignore` to exclude the file:**
   ```bash
   echo "firebase-service-account.json" >> .gitignore
   ```

4. **Update the Firebase initialization:**
   
   Edit `app/modules/core/services/firebase/firebase_service.py`:
   ```python
   @classmethod
   def initialize(cls, credentials_path: Optional[str] = None):
       if cls._initialized:
           return
       
       try:
           # For development, use service account file
           if credentials_path is None:
               credentials_path = "firebase-service-account.json"
           
           if credentials_path and os.path.exists(credentials_path):
               cred = credentials.Certificate(credentials_path)
               firebase_admin.initialize_app(cred)
           else:
               # Fallback to default credentials
               firebase_admin.initialize_app()
           
           cls._initialized = True
           print("✅ Firebase Admin SDK initialized successfully")
       except Exception as e:
           print(f"❌ Failed to initialize Firebase Admin SDK: {e}")
           raise
   ```

### Option 2: Using Environment Variable (Production)

1. **Set the environment variable:**
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="/path/to/firebase-service-account.json"
   ```

2. **Or add to your `.env` file:**
   ```bash
   GOOGLE_APPLICATION_CREDENTIALS=/path/to/firebase-service-account.json
   ```

3. **The Firebase SDK will automatically use this credential**

### Option 3: Using Application Default Credentials (Cloud Deployment)

When deploying to Google Cloud (App Engine, Cloud Run, GKE), the Firebase Admin SDK will automatically use the service account associated with the compute instance. No additional configuration needed!

## Installation

1. **Install dependencies:**
   ```bash
   cd eblood_bank_api
   pip install -r requirements.txt
   ```

2. **Verify Firebase Admin SDK is installed:**
   ```bash
   pip show firebase-admin
   ```

## Testing

1. **Start the backend server:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 4548
   ```

2. **Check the startup logs:**
   You should see:
   ```
   ✅ Firebase Admin SDK initialized successfully
   ```

3. **Test Google Sign-In from the mobile app:**
   - Open the app
   - Click "Se connecter avec Google"
   - Complete the sign-in flow
   - Fill in registration details
   - Submit

   The backend should now successfully verify the Firebase ID token!

## Troubleshooting

### Error: "Failed to initialize Firebase Admin SDK"

**Solution:** Make sure the service account JSON file exists and is valid.

```bash
# Check if file exists
ls -la firebase-service-account.json

# Verify it's valid JSON
cat firebase-service-account.json | python -m json.tool
```

### Error: "Invalid Firebase token"

**Possible causes:**
1. Token has expired (tokens expire after 1 hour)
2. Token was issued for a different Firebase project
3. Clock skew between client and server

**Solution:**
- Make sure the Firebase project ID in the token matches: `e-blood-bankv1-1`
- Check server time is synchronized
- Try signing in again to get a fresh token

### Error: "GOOGLE_APPLICATION_CREDENTIALS not set"

**Solution:** Either:
1. Set the environment variable
2. Place `firebase-service-account.json` in the backend root
3. Update the initialization code to specify the path

## Security Best Practices

1. **Never commit service account keys to version control**
   - Always add to `.gitignore`
   - Use environment variables in production

2. **Rotate service account keys regularly**
   - Generate new keys every 90 days
   - Delete old keys from Firebase Console

3. **Use least privilege**
   - The service account only needs Firebase Authentication permissions
   - No need for Firestore, Storage, or other permissions

4. **Monitor usage**
   - Check Firebase Console for unusual authentication patterns
   - Set up alerts for failed authentication attempts

## Files Modified

- `requirements.txt` - Added `firebase-admin==6.5.0`
- `app/modules/core/services/firebase/firebase_service.py` - New Firebase service
- `app/lifespan/startup.py` - Initialize Firebase on startup
- `app/modules/eblood_connect/api/controller/eblood_connect_controller.py` - Use Firebase SDK
- `app/modules/health_structures_org/api/controller/hospital_controller.py` - Use Firebase SDK

## Additional Resources

- [Firebase Admin SDK Documentation](https://firebase.google.com/docs/admin/setup)
- [Verify ID Tokens](https://firebase.google.com/docs/auth/admin/verify-id-tokens)
- [Service Account Keys](https://cloud.google.com/iam/docs/creating-managing-service-account-keys)

