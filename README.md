# Personalized AI for One-to-One Colleague Streaks

A Flask-based real-time chat application with AI-powered personalized challenges, streak tracking, and diamond rewards. Features room-based chat, image generation using Stable Diffusion, and motivational text generation using LLMs.

## Features

- **Real-time Chat**: WebSocket-based messaging with room support, private messages, and admin controls
- **Streak Tracking**: Daily achievement system with consecutive day tracking
- **Diamond Rewards**: Milestone-based rewards at 5, 10, 15, 20, 25, and 30-day streaks
- **AI-Generated Challenges**: Personalized challenge images and motivational text
- **Image Hosting**: IMGBB integration for image uploads and sharing
- **User Management**: Profile system with avatars, settings, and achievements

## Project Structure

```
Personalized AI for One-to-One Colleague Streaks/
├── app.py                          # Application entry point
├── config.json                     # Configuration file (API keys, database URI)
├── requirements.txt                # Python dependencies
├── generate_challenge.py           # Challenge generation script
├── hf_inference.py                # Hugging Face LLM inference
├── website/                        # Main application package
│   ├── __init__.py                # Flask app factory
│   ├── models.py                  # Database models (User, Room, Message, etc.)
│   ├── views.py                   # Route handlers and SocketIO events
│   ├── auth.py                    # Authentication routes (login, register)
│   ├── functions.py               # Helper functions (streaks, diamonds, uploads)
│   ├── extensions.py              # Flask-SocketIO initialization
│   ├── static/                    # CSS, JavaScript, images
│   └── templates/                 # HTML templates
├── diffusion/                     # Image generation module
│   ├── img2img_inference.py       # Modal Stable Diffusion integration
│   └── modal_stable_diffusion.py  # Modal deployment configuration
└── instance/                       # Database files
    └── database.db                # SQLite database
```

## Architecture & Components

### Chat Service

The chat service uses **Flask-SocketIO** for real-time bidirectional communication:

- **SocketIO Events**:
  - `join_room`: User joins a chat room
  - `leave_room`: User leaves a chat room
  - `new_message`: Handles incoming messages with sanitization and profanity filtering
  - `message`: Broadcasts messages to all users in a room

- **Message Flow**:
  1. Client sends message via SocketIO
  2. Server sanitizes HTML (Bleach) and filters profanity
  3. Message saved to SQLite database
  4. Message broadcasted to all room members
  5. Supports commands (e.g., `/admins`) and private messages

- **Room Management**:
  - Public and private rooms
  - Invite codes for private rooms
  - Admin controls and user management
  - Room creation, joining, leaving, and editing

### Home Page

The home page (`/home`) displays:

- **Streak Calculation**: Tracks consecutive days with achievements
  - Valid if achievement exists today or yesterday
  - Counts backwards from current date
  - Resets if streak is broken

- **Diamond Rewards**: Milestone-based system
  - 5 days → 10 diamonds
  - 10 days → 15 diamonds
  - 15 days → 25 diamonds
  - 20 days → 40 diamonds
  - 25 days → 70 diamonds
  - 30 days → 100 diamonds
  - Prevents duplicate rewards using `last_diamond_milestone`

- **Challenge Display**: Shows AI-generated challenge image and motivational text
  - Image generated via Modal Stable Diffusion (img2img)
  - Text generated via Hugging Face Llama 3.2 1B Instruct
  - Stored in user's `challenge_image_url` and `challenge_motivational_text`

### Deployed AI Models

#### 1. Modal AI - Stable Diffusion 2.1

- **Purpose**: Image-to-image generation for personalized challenges
- **Endpoint**: `https://khaledaivr--stable-diffusion-2-1-generate-img2img-endpoint.modal.run`
- **Usage**: Takes user avatar and challenge text, generates transformed image
- **Integration**: `diffusion/img2img_inference.py` handles API calls

#### 2. Hugging Face - Llama 3.2 1B Instruct

- **Purpose**: Text generation for motivational challenge descriptions
- **API**: Hugging Face Router API (`https://router.huggingface.co/v1/chat/completions`)
- **Model**: `meta-llama/Llama-3.2-1B-Instruct:novita`
- **Integration**: `hf_inference.py` provides `inference()` function

#### 3. IMGBB

- **Purpose**: Image hosting and uploads
- **Usage**: User avatars, challenge images, chat image uploads
- **Integration**: `website/functions.py` → `upload_to_imgbb()`

## Setup Instructions

### Prerequisites

- Python 3.8+
- pip
- Modal CLI (for image generation)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Tokens

#### Modal AI Token

Set up Modal authentication for Stable Diffusion image generation:

```bash
modal token set --token-id your_modal_token_id --token-secret your_modal_token_secret
```

**Note**: The Stable Diffusion model is already deployed. The token allows your local application to authenticate with Modal's API.

#### Hugging Face Token

Set the Hugging Face token as an environment variable:

```bash
export HF_TOKEN='your_huggingface_token_here'
```

For permanent setup, add to your shell profile (`~/.zshrc`, `~/.bashrc`, etc.):

```bash
echo 'export HF_TOKEN="your_huggingface_token_here"' >> ~/.zshrc
source ~/.zshrc
```

#### IMGBB Key

Create `config.json` from the template:

```bash
cp config.json.example config.json
```

Then edit `config.json` and add your IMGBB API key:

```json
{
  "IMGBB_KEY": "your_imgbb_api_key_here",
  "SECRET_KEY": "your-secret-key-change-in-production",
  "UPLOAD_FOLDER": "uploads/",
  "SQLALCHEMY_DATABASE_URI": "sqlite:///instance/database.db",
  "GIPHY_API_KEY": "your_giphy_api_key_here"
}
```

**Note**: `config.json` is excluded from git for security. Use `config.json.example` as a template.

### 3. Database Initialization

The database is automatically created on first run. The SQLite database will be created at `instance/database.db` when you start the application.

### 4. Verify Configuration

Check that `config.json` exists (create from `config.json.example` if needed) and contains:

```json
{
  "IMGBB_KEY": "your_imgbb_api_key_here",
  "SECRET_KEY": "your-secret-key-change-in-production",
  "UPLOAD_FOLDER": "uploads/",
  "SQLALCHEMY_DATABASE_URI": "sqlite:///instance/database.db",
  "GIPHY_API_KEY": "your_giphy_api_key_here"
}
```

## Running the Application

### Start the Flask Server

```bash
python app.py
```

The application will start in debug mode on `http://localhost:5000` (or `http://127.0.0.1:5000`).

### Access the Application

1. Open your browser and navigate to `http://localhost:5000`
2. Register a new account or login
3. Upload a profile image (required for challenge generation)
4. Create or join a chat room
5. Start chatting!

### Generate Challenges for Users

To generate personalized challenges for a user:

```bash
python generate_challenge.py <user_id> [--challenge-index <index>]
```

**Example**:
```bash
# Generate first challenge (index 0)
python generate_challenge.py abc123-def456-ghi789

# Generate specific challenge (e.g., index 2 = "Meditate Minute")
python generate_challenge.py abc123-def456-ghi789 --challenge-index 2
```

**Available Challenges**:
- 0: "take a walk in the forest"
- 1: "Stretch Break"
- 2: "Meditate Minute"
- 3: "Yoga Flow"
- 4: "Healthy Snack"
- 5: "Meal Prep"
- 6: "Breath Focus"
- 7: "Balance Hold"
- 8: "Posture Reset"
- 9: "Hydration Boost"

**Process**:
1. Downloads user's avatar from `user.img` URL
2. Generates challenge image using Modal Stable Diffusion (img2img)
3. Generates motivational text using Hugging Face Llama
4. Uploads generated image to IMGBB
5. Updates user's `challenge_image_url` and `challenge_motivational_text` in database

## Usage Examples

### Basic Chat Flow

1. **Register/Login**: Create account or login with existing credentials
2. **Upload Avatar**: Go to Settings and upload a profile image (required for challenges)
3. **Create/Join Room**: Create a new room or join an existing public room
4. **Chat**: Send messages, images, GIFs, and emojis in real-time
5. **Achievements**: Click on images in chat to mark daily achievements (single or double tap)
6. **View Streaks**: Check home page for current streak and diamond rewards

### Challenge Generation Workflow

1. **User Setup**: Ensure user has an avatar image uploaded
2. **Generate Challenge**: Run `generate_challenge.py` with user ID
3. **View Challenge**: User sees challenge on home page (`/home`)
4. **Complete Challenge**: User marks achievement in chat
5. **Track Progress**: Streak and diamonds update automatically

### Database Models

- **User**: Profile, streaks, diamonds, challenges
- **Room**: Chat rooms with public/private settings
- **Message**: Chat messages with timestamps
- **ImageAchievement**: Daily achievements for streak tracking

## Dependencies

Key dependencies (see `requirements.txt` for full list):

- **Flask** - Web framework
- **Flask-SocketIO** - WebSocket support
- **Flask-Login** - User session management
- **SQLAlchemy** - ORM for database
- **Bleach** - HTML sanitization
- **better-profanity** - Profanity filtering
- **Pillow** - Image processing
- **requests** - HTTP client for API calls

## Notes

- First Modal API request may take 30-60 seconds (model loading)
- Challenge generation requires user avatar to be set
- Streaks reset if no achievement for 2+ consecutive days
- Database is SQLite (file-based, no separate server needed)
- Debug mode is enabled by default in `app.py` (change for production)

## Troubleshooting

**Modal API errors**: Verify token is set correctly with `modal token list`

**Hugging Face errors**: Check `HF_TOKEN` environment variable is set

**Image upload fails**: Verify IMGBB key in `config.json`

**Database errors**: Ensure `instance/` directory exists and is writable

**Challenge generation fails**: Ensure user has an avatar image URL set
