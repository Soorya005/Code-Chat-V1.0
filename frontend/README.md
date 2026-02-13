# CodeChat Frontend

Modern React frontend for the CodeChat AI-powered codebase query system.

## Features

- 🔐 **Authentication** - Secure login and registration
- 📁 **Repository Management** - Upload and manage GitHub repositories
- 💬 **AI Chat Interface** - Ask questions about your code
- 📄 **Code Display** - Monaco editor for syntax-highlighted code viewing
- 🎨 **Modern UI** - Gradient backgrounds, glassmorphism, smooth animations

## Tech Stack

- **React** - UI library
- **Vite** - Build tool
- **React Router** - Navigation
- **Axios** - HTTP client
- **Monaco Editor** - Code display

## Setup

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment

Create `.env` file:

```
VITE_API_URL=http://localhost:8000
```

### 3. Run Development Server

```bash
npm run dev
```

The app will be available at: http://localhost:5173

## Project Structure

```
src/
├── components/         # Reusable components
│   ├── ChatInterface.jsx
│   ├── RepositoryList.jsx
│   └── *.css
├── pages/             # Page components
│   ├── Login.jsx
│   ├── Register.jsx
│   ├── Dashboard.jsx
│   └── *.css
├── context/           # React context
│   └── AuthContext.jsx
├── services/          # API services
│   └── api.js
├── App.jsx            # Main app component
└── main.jsx           # Entry point
```

## Usage

### 1. Register/Login

- Create an account or login with existing credentials
- JWT token is stored in localStorage

### 2. Upload Repository

- Click "Add" button in sidebar
- Enter GitHub repository URL
- Wait for indexing (5-15 minutes)

### 3. Ask Questions

- Select a repository from sidebar
- Type your question in the chat input
- View AI response with retrieved code chunks
- Click on code chunks to expand and view code

## Build for Production

```bash
npm run build
```

The build output will be in the `dist/` directory.

## Deploy to Netlify

1. Push code to GitHub
2. Connect repository to Netlify
3. Set build command: `npm run build`
4. Set publish directory: `dist`
5. Add environment variable: `VITE_API_URL=<your-backend-url>`

## Features Explained

### Authentication

- JWT-based authentication
- Protected routes (redirect to login if not authenticated)
- Auto-login on page refresh (if token exists)

### Repository Management

- Upload GitHub repositories
- Real-time status updates (polling every 10 seconds)
- Status indicators: ✅ Ready, ⏳ Indexing, ❌ Failed

### Chat Interface

- Message history loaded from backend
- Real-time query processing
- Code chunks displayed with:
  - File path and line numbers
  - Similarity score
  - Syntax highlighting (Monaco editor)
  - Expandable/collapsible view

### UI/UX

- Gradient backgrounds with animations
- Glassmorphism effects
- Smooth transitions
- Loading states
- Error handling
- Responsive design

## Troubleshooting

### API Connection Error

- Check if backend is running on port 8000
- Verify `VITE_API_URL` in `.env`
- Check CORS configuration in backend

### Monaco Editor Not Loading

- Ensure `@monaco-editor/react` is installed
- Check browser console for errors
- Try clearing browser cache

## For Viva

**Key Points:**

1. **Component Structure** - Modular, reusable components
2. **State Management** - React Context for auth, local state for UI
3. **API Integration** - Axios with interceptors for auth tokens
4. **Routing** - Protected routes, public routes, redirects
5. **UI Design** - Modern, professional, gradient-based design
6. **Code Display** - Monaco editor for syntax highlighting
7. **Real-time Updates** - Polling for repository status

**Demo Flow:**

1. Show registration/login
2. Upload a small repository
3. Show indexing status
4. Ask questions when ready
5. Expand code chunks
6. Explain RAG pipeline visualization
