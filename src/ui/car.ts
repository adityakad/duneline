import { createContext, useContext } from 'react'
import { DUSTER } from '../cars/duster'
import type { CarInfo, PriceBasis } from '../data'

/** The car this page is about */
export const CarContext = createContext<CarInfo>(DUSTER)
/** From one car's page to another's, keeping the price type */
export const pageOf = (from: CarInfo, to: CarInfo, basis: PriceBasis) => `${from.path ? '../' : './'}${to.path}${basis === 'road' ? '?price=road' : ''}`
export const useCar = () => useContext(CarContext)
