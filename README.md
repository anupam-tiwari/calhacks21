# CalHacks 12 Project

This project is a full-stack application built for CalHacks 12 hackathon.

## Project Structure

```
calhacks12/
├── frontend/          # Next.js frontend application
├── server/           # FastAPI backend server
└── test/             # Test files
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 16+
- Docker (for running containers)

### Environment Variables

Create a `.env` file in the root directory with the following variables:

```bash
# Groq API Key (for LLM functionality)
GROQ_API_KEY=your_groq_api_key_here

# Browserbase API Key (for browser automation)
BROWSERBASE_API_KEY=your_browserbase_api_key_here

# Lava API Keys (for payment/forwarding)
LAVA_SECRET_KEY=your_lava_secret_key_here
LAVA_CONNECTION_SECRET=your_lava_connection_secret_here
LAVA_PRODUCT_SECRET=your_lava_product_secret_here
```

### Backend Setup

1. Navigate to the server directory:
```bash
cd server
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Run the server:
```bash
python main.py
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend/my-app
```

2. Install dependencies:
```bash
npm install
```

3. Create a `.env.local` file with the environment variables (see above)

4. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Features

- FastAPI backend with dynamic endpoint generation
- Browser automation using Browserbase
- LLM integration with Groq
- Next.js frontend with modern UI
- Docker containerization support

## Security Note

**DO NOT commit any API keys or secrets to version control.** All sensitive information should be stored in environment variables and excluded via `.gitignore`.

## License

This project was created for CalHacks 12 hackathon.
