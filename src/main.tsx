import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource-variable/anybody/standard.css'
import '@fontsource-variable/instrument-sans/standard.css'
import './styles/site.css'
import { App } from './App'
import { CARS } from './data'
import { CarContext } from './ui/car'

// each car has its own page, and the page says which car it is
const car = CARS.find((c) => c.id === document.documentElement.dataset.car) ?? CARS[0]

createRoot(document.getElementById('root')!).render(<StrictMode><CarContext value={car}><App /></CarContext></StrictMode>)
