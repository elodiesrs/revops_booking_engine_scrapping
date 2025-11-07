# Booking Engine Detector

A modern web application for analyzing hotel websites to identify their booking engine providers. Built with React, TypeScript, and Tailwind CSS, this tool helps detect which booking engine technology is being used by scanning various technical indicators.

## ✨ Features

### Analysis Capabilities
- **Bulk URL Analysis**: Process multiple hotel websites simultaneously with real-time feedback
- **Smart Validation**: Automatic URL validation with instant feedback on valid/invalid entries
- **CSV Import**: Upload CSV files containing lists of URLs for bulk analysis
- **Processing Steps Visualization**: Watch detailed progress through each analysis phase
- **Confidence Scoring**: Get confidence levels (Very High, High, Medium, Low) for each detection
- **Export Results**: Download complete analysis results as timestamped CSV files

### User Interface
- **Modern Design**: Clean, professional interface with smooth animations and transitions
- **Gradient Border Effects**: Beautiful animated gradient borders on key UI elements
- **Real-time Feedback**: Live validation badges showing URL count and status
- **Collapsible Results**: Expandable/collapsible sections for processed URLs
- **Responsive Layout**: Fully responsive design that works on all devices
- **Dark/Light Mode Ready**: Design system prepared for theme switching

### Engine Management
- **Pre-configured Engines**: Comes with 8+ major booking engine providers
- **Custom Engine Support**: Add, edit, and manage custom booking engine detection patterns
- **Toggle Engines**: Enable/disable specific engines for targeted analysis
- **Detection Patterns**: Configure script domains, iframe domains, and confidence levels

## 🚀 Technology Stack

- **React 18** - Modern UI library with hooks
- **TypeScript** - Type-safe development
- **Vite** - Lightning-fast build tool and dev server
- **Tailwind CSS** - Utility-first styling with custom design tokens
- **Radix UI** - Accessible, unstyled component primitives
- **React Hook Form** - Performant form handling with validation
- **Sonner** - Beautiful toast notifications
- **Lucide React** - Consistent icon library
- **TanStack Query** - Powerful data synchronization

## 📁 Project Structure

```
src/
├── components/
│   ├── ui/                    # Shadcn UI components (30+ components)
│   ├── AnalysisScreen.tsx     # Results screen with export functionality
│   ├── EngineForm.tsx         # Engine creation/edit form
│   ├── HomeScreen.tsx         # Landing page with URL input
│   ├── NavLink.tsx            # Navigation link component
│   ├── ProcessedUrlItem.tsx   # Individual URL result item with status
│   ├── ProcessedUrlsList.tsx  # Collapsible list of processed URLs
│   ├── ProcessingSteps.tsx    # Visual processing step indicator
│   ├── ResultsTable.tsx       # Final results in table format
│   ├── SettingsDrawer.tsx     # Mobile-friendly settings drawer
│   ├── SettingsModal.tsx      # Settings modal for engine management
│   └── UrlInput.tsx           # Advanced URL input with validation
├── data/
│   ├── booking-engines-full.ts    # Complete engine database
│   ├── booking_engine_patterns.json # JSON engine patterns
│   └── mock-engines.ts            # Development mock data
├── hooks/
│   ├── useAnalysis.ts         # Analysis state and logic
│   ├── useEngines.ts          # Engine management operations
│   ├── use-mobile.tsx         # Mobile detection hook
│   └── use-toast.ts           # Toast notification hook
├── services/
│   └── api.ts                 # API service layer with mock support
├── types/
│   └── booking-engine.ts      # TypeScript type definitions
├── utils/
│   ├── export.ts              # CSV export with timestamps
│   └── url.ts                 # URL parsing and validation
├── pages/
│   ├── Index.tsx              # Main page coordinator
│   └── NotFound.tsx           # 404 page
├── lib/
│   └── utils.ts               # Utility functions
├── index.css                  # Design system and CSS variables
└── main.tsx                   # Application entry point
```

## 🎨 Design System

The application uses a comprehensive design system built with:

- **HSL Color Variables**: Semantic color tokens for consistent theming
- **CSS Custom Properties**: Centralized design tokens in `index.css`
- **Tailwind Configuration**: Extended configuration in `tailwind.config.ts`
- **Custom Animations**: Fade-in, slide-in, pulse, and gradient border animations
- **Gradient Effects**: Animated gradient borders with customizable colors

### Key Design Features

- Semantic color tokens (primary, secondary, accent, muted, etc.)
- Responsive typography scale
- Consistent spacing and sizing
- Smooth transitions and animations
- Accessible color contrasts
- Custom shadow and glow effects

## 🔧 Component Architecture

### Core Components

- **HomeScreen**: Landing page with HiJiffy branding and URL input
- **AnalysisScreen**: Shows real-time analysis progress and final results
- **UrlInput**: Advanced textarea with:
  - Auto-resize functionality
  - Real-time validation badges
  - Invalid URL highlighting
  - CSV file upload support
  - Animated submit button
- **ProcessedUrlsList**: Collapsible list with smooth animations
- **ProcessedUrlItem**: Individual URL status with processing steps
- **ProcessingSteps**: Step-by-step progress visualization
- **ResultsTable**: Clean table view with confidence color coding
- **SettingsModal**: Tabbed interface for engine management
- **EngineForm**: Comprehensive form for engine configuration

### Custom Hooks

- **useAnalysis**: 
  - Manages analysis state
  - Handles URL processing
  - Provides processing step feedback
  - Error handling and recovery
- **useEngines**: 
  - CRUD operations for engines
  - Local storage persistence
  - Enable/disable functionality

### Utilities

- **export.ts**: 
  - CSV generation with proper formatting
  - Timestamped filenames
  - Success notifications
- **url.ts**: 
  - URL validation with regex
  - Protocol handling (http/https)
  - Domain validation

## 📦 Getting Started

### Prerequisites

- Node.js 18+ or Bun
- npm, yarn, or bun package manager

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd booking-engine-detector
```

2. Install dependencies:
```bash
npm install
# or with bun
bun install
```

3. Start the development server:
```bash
npm run dev
# or with bun
bun dev
```

4. Open your browser to `http://localhost:8080`

### Build for Production

```bash
npm run build
# or with bun
bun run build
```

The optimized build will be in the `dist` directory.

## 📖 Usage Guide

### Analyzing Hotel Websites

1. **Enter URLs**: 
   - Type or paste hotel website URLs (one per line)
   - Or upload a CSV file with URLs
   - Watch real-time validation feedback

2. **Start Analysis**:
   - Click the animated arrow button
   - View processing steps for each URL
   - Monitor progress with the completion counter

3. **View Results**:
   - Expand/collapse processed URLs list
   - See detected engines with confidence scores
   - Review detection methods (Script/Iframe)
   - Check the final results table

4. **Export Data**:
   - Click "Download CSV" button
   - Get timestamped CSV file with all results

### Managing Booking Engines

1. **Access Settings**:
   - Click the settings icon (top-left corner)
   - Navigate to "Booking Engines" tab

2. **Toggle Engines**:
   - Use switches to enable/disable engines
   - Only enabled engines are used in analysis

3. **Add Custom Engine**:
   - Click "+ Add New Engine"
   - Enter engine name
   - Add script domains (e.g., `widget.example.com`)
   - Add iframe domains (e.g., `booking.example.com`)
   - Set confidence level
   - Save configuration

4. **Edit Engines**:
   - Click pencil icon on any engine
   - Modify patterns and settings
   - Save changes

### Detection Pattern Configuration

Each booking engine can be configured with:

- **Script Domains**: Domains found in `<script src="">` tags
- **Iframe Domains**: Domains found in `<iframe src="">` tags
- **Confidence Level**: 
  - **Very High** (90-100%): Unique, definitive indicators
  - **High** (75-90%): Strong, reliable patterns
  - **Medium** (60-75%): Common but not definitive
  - **Low** (40-60%): Weak or ambiguous patterns

## 🏢 Pre-configured Booking Engines

The application includes 8 major booking engine providers:

1. **D-Edge** - Very High confidence
2. **SiteMinder** - Very High confidence
3. **Cloudbeds** - High confidence
4. **Booking.com** - Very High confidence
5. **Synxis** - High confidence
6. **Vertical Booking** - High confidence
7. **HotelsPro** - Medium confidence
8. **FastBooking** - High confidence

## 🎯 Development Best Practices

- **Type Safety**: Comprehensive TypeScript types throughout
- **Component Architecture**: Small, focused, reusable components
- **Separation of Concerns**: Clear distinction between UI, logic, and data
- **Custom Hooks**: Reusable logic extracted into hooks
- **Accessibility**: Radix UI ensures WCAG compliance
- **Performance**: Optimized with Vite and React best practices
- **Code Quality**: ESLint configuration for consistent code style

## 🔄 Future Enhancements

The codebase is prepared for backend integration:

- API service layer ready for real backend connection
- WebSocket support for real-time updates
- Mock implementation easily replaceable
- Error handling and retry logic in place
- Progress callback architecture ready

## 📄 License

MIT

## 🤝 Support

For issues, questions, or contributions, please open an issue in the repository.

---

Built with ❤️ for HiJiffy
