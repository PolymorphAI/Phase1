# PolyMorph-AI Frontend

A modern, advanced React TypeScript frontend for the PolyMorph-AI self-decomposing polymer generation system, inspired by the Duties website design.

## 🚀 Features

### Modern Design
- **Minimal & Clean**: Inspired by the Duties website aesthetic
- **Responsive**: Works perfectly on desktop, tablet, and mobile
- **Smooth Animations**: Framer Motion powered transitions
- **Dark/Light Mode Ready**: CSS custom properties for easy theming

### Authentication System
- **Protected Routes**: Secure access to polymer generation
- **JWT Token Management**: Automatic token handling
- **User Session Management**: Persistent login state
- **Form Validation**: Real-time input validation

### Polymer Generation
- **Domain-Specific Design**: Agriculture, Water Management, Urban Planning
- **Trigger Conditions**: pH, temperature, microbial presence, UV light, etc.
- **Real-time Generation**: Instant AI-powered polymer creation
- **Molecular Visualization**: 2D structure rendering with SmilesDrawer

### Advanced Features
- **Molecular Properties**: Detailed chemical analysis
- **Nomenclature Generation**: IUPAC-like naming system
- **Score Evaluation**: Degradability and synthesizability metrics
- **Kill Switch Detection**: Automatic functional group identification

## 🛠️ Tech Stack

- **React 18** with TypeScript
- **Vite** for fast development and building
- **Tailwind CSS** for styling
- **Framer Motion** for animations
- **React Query** for data fetching
- **React Router** for navigation
- **React Hook Form** for form management
- **Lucide React** for icons
- **Axios** for API communication

## 📦 Installation

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Start Development Server**
   ```bash
   npm run dev
   ```

3. **Build for Production**
   ```bash
   npm run build
   ```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the root directory:
```env
VITE_API_URL=http://localhost:8000
```

### Backend Connection
The frontend is configured to connect to your FastAPI backend at `http://localhost:8000`. Make sure your backend is running before using the frontend.

## 🎨 Design System

### Color Palette
- **Primary**: Monochromatic grays with accent colors
- **Semantic Colors**: Success (green), Warning (yellow), Error (red)
- **Background**: Clean white with subtle patterns

### Typography
- **Primary Font**: Inter (Google Fonts)
- **Monospace**: JetBrains Mono for code/SMILES
- **Display**: Clash Display for headings

### Components
- **Cards**: Elevated containers with subtle shadows
- **Buttons**: Interactive with hover and active states
- **Inputs**: Clean, accessible form controls
- **Modals**: Overlay dialogs with backdrop blur

## 🔐 Authentication Flow

1. **Landing Page**: Public access with call-to-action
2. **Login/Register**: Secure authentication forms
3. **Dashboard**: Protected polymer generation interface
4. **Auto-logout**: Token expiration handling

## 🧬 Polymer Generation Workflow

1. **Domain Selection**: Choose application area (Agriculture, Water, Urban)
2. **Trigger Configuration**: Select environmental conditions
3. **AI Generation**: Backend processes and creates polymer
4. **Results Display**: Comprehensive molecular analysis
5. **Visualization**: 2D structure rendering

## 📱 Responsive Design

- **Desktop**: Full-featured interface with side-by-side panels
- **Tablet**: Optimized layout with stacked sections
- **Mobile**: Touch-friendly controls and readable text

## 🎯 Performance

- **Code Splitting**: Automatic route-based splitting
- **Lazy Loading**: Components load on demand
- **Optimized Images**: WebP format with fallbacks
- **Caching**: React Query for efficient data management

## 🔧 Development

### Project Structure
```
src/
├── components/     # Reusable UI components
├── pages/         # Route components
├── hooks/         # Custom React hooks
├── utils/         # Utility functions
├── types/         # TypeScript definitions
└── styles/        # Global styles
```

### Key Components
- `MoleculeViewer`: SMILES structure visualization
- `LoadingSpinner`: Animated loading states
- `AuthProvider`: Authentication context
- `DashboardPage`: Main polymer generation interface

## 🚀 Deployment

### Build
```bash
npm run build
```

### Serve
```bash
npm run preview
```

### Production
Deploy the `dist` folder to your hosting provider (Vercel, Netlify, etc.)

## 🔗 API Integration

The frontend integrates with your FastAPI backend through:
- **Polymer Generation**: `/api/generate`
- **Prediction**: `/api/predict`
- **History**: `/api/history`
- **Authentication**: `/api/auth/*`

## 🎨 Customization

### Theming
Modify CSS custom properties in `src/styles/globals.css`:
```css
:root {
  --primary: 240 5.9% 10%;
  --background: 0 0% 100%;
  /* ... other variables */
}
```

### Domain Configuration
Update domain settings in `src/utils/constants.ts`:
```typescript
export const DOMAIN_CONFIGS = {
  agriculture: {
    name: 'Agriculture',
    description: '...',
    icon: '🌾',
    // ... other properties
  }
}
```

## 📄 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 🆘 Support

For issues and questions:
1. Check the documentation
2. Search existing issues
3. Create a new issue with details

---

**Built with ❤️ for sustainable polymer science** 