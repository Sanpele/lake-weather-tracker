import HomePage from './pages/HomePage'
import { isClassicMap } from './utils/mapPage'
import './App.css'

function App() {
  return <HomePage classicMap={isClassicMap(window.location.pathname)} />
}

export default App
