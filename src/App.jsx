import './styles/global.css';
import { HashRouter } from 'react-router-dom';
import { GoogleOAuthProvider } from '@react-oauth/google';
import AppRoutes from './routes';

function App() {
  const googleClientId = import.meta.env.VITE_GOOGLE_CLIENT_ID || '';
  return (
    <GoogleOAuthProvider clientId={googleClientId}>
      <HashRouter>
        <AppRoutes />
      </HashRouter>
    </GoogleOAuthProvider>
  );
}

export default App;
