# Dashboard with OAuth2 Login 
This project demonstrates how **OAuth2**, **OpenID Connect (OIDC)**, and **Single Sign-On (SSO)** work by implementing a simple Flask web application that lets users log in with their **Google account** and view a personalized dashboard.  

The dashboard displays:  
- The user’s profile info (name, email, picture)  
- The next 5 upcoming Google Calendar events (fetched using the Google Calendar API)

<p align="center">
  <img src="Screenshots/Screenshot1.png" width="45%">
  <img src="Screenshots/Screenshot2.png" width="45%">
</p>
<p align="center">
  <img src="Screenshots/Screenshot3.png" width="45%">
  <img src="Screenshots/Screenshot4.png" width="45%">
</p>

---

This project does not rely on external OAuth libraries such as `oauthlib`. Instead, it manually constructs the OAuth2 flow (authorization request, token exchange, ID token decoding, access token usage) to make the steps more transparent.  

**Disclaimer**: This implementation is for demo purposes only. It is not fully secure and should not be used in production as-is. For production, libraries like `oauthlib` or `authlib` and secure token verification should be used.

---

## Setup and Installation  

### 1. Clone the repo  
```bash
git clone https://github.com/BiancaM30/Dashboard_OAuth_Login.git
cd OAuth2-Dashboard-Demo
```

### 2. Create a virtual environment  
```bash
python -m venv venv
source venv/bin/activate   # on macOS/Linux
venv\Scripts\activate      # on Windows
```

### 3. Install dependencies  
```bash
pip install -r requirements.txt
```

### 4. Configure Google Cloud Console

You need to set up **OAuth 2.0 Client ID credentials** in Google Cloud Console:

1. Go to [Google Cloud Console](https://console.cloud.google.com/).  
2. **Enable the Google Calendar API** for your project (`APIs & Services > Library`).  
3. Configure the **OAuth Consent Screen** (basic info: app name, support email, etc.).  
4. Create **OAuth 2.0 Credentials**:  
   - Go to `APIs & Services > Credentials`.  
   - Click **Create Credentials > OAuth Client ID**.  
   - Select **Web Application**.  
   - Add `http://localhost:5000/google/callback` as an **Authorized Redirect URI**.  
   - Copy the generated **Client ID** and **Client Secret**.  


### 5. Set up environment variables  
Create a `.env` file in the project root:  

```
GOOGLE_CLIENT_ID=your_client_id_here
GOOGLE_CLIENT_SECRET=your_client_secret_here
REDIRECT_URI=http://localhost:5000/google/callback
```

Get these values from your Google Cloud Console (OAuth 2.0 Client ID setup).

### 6. Run the app  
```bash
python app.py
```

App will run at: [http://localhost:5000](http://localhost:5000)  

---
## Project Structure  

```
├── app.py                  # Flask app with OAuth2 flow
├── requirements.txt        # Dependencies
├── .gitignore
├── static/
│   ├── login.css           # Styling for login page
│   ├── dashboard.css       # Styling for dashboard page
├── templates/
│   ├── login_page.html     # Login page template
│   ├── dashboard_page.html # Dashboard template
└── Screenshots/            # Demo screenshots
```

## How OAuth2 Works  

1. **Authorization Request**  
   - User clicks “Sign in with Google” -> the app redirects to Google’s OAuth2 authorization endpoint with `client_id`, `redirect_uri`, `scope`, etc.  

2. **Authorization Grant**  
   - User authenticates with Google and consents  
   - Google redirects back to the app with an authorization code  

3. **Token Exchange**  
   - The app sends this code to Google’s token endpoint, along with `client_id` and `client_secret`  
   - Google responds with:  
     - An **ID Token** (JWT, contains user profile info)  
     - An **Access Token** (used to call Google APIs)  

4. **User Info and Session**  
   - The ID token is decoded to get user’s name, email, and picture  
   - Access token is stored in the session  

5. **API Call (Google Calendar)**  
   - The app uses the access token in the Authorization header to fetch upcoming events from the Calendar API  

---
