import { createContext, useContext } from 'react'
import { DUSTER } from '../cars/duster'
import type { CarInfo } from '../data'

/** The car this page is about */
export const CarContext = createContext<CarInfo>(DUSTER)
export const useCar = () => useContext(CarContext)
