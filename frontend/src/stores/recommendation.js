import { defineStore } from 'pinia'
import { getRecommendations, getStations, getStation } from '../api/recommendation'
import { CITY_OPTIONS, DEFAULT_QUERY, adaptRecommendationResponse } from '../utils/contracts'

function getCityConfig(cityValue) {
  return CITY_OPTIONS.find((city) => city.value === cityValue) || CITY_OPTIONS[0]
}

function buildCityQuery(cityValue, baseQuery = DEFAULT_QUERY) {
  const city = getCityConfig(cityValue)
  return {
    ...baseQuery,
    origin_latitude: city.center[0],
    origin_longitude: city.center[1],
    destination_latitude: city.defaultDestination[0],
    destination_longitude: city.defaultDestination[1]
  }
}

function emptyResult(query) {
  return {
    userId: '',
    algorithm: query.algorithm,
    query: { ...query },
    items: []
  }
}

export const useRecommendationStore = defineStore('recommendation', {
  state: () => ({
    selectedCity: 'beijing',
    query: { ...DEFAULT_QUERY },
    algorithm: DEFAULT_QUERY.algorithm,
    result: emptyResult(DEFAULT_QUERY),
    selectedStationId: null,
    selectedStationDetail: null,
    stations: [],
    loading: false,
    stationLoading: false
  }),
  getters: {
    recommendations: (state) => state.result.items,
    selectedRecommendation: (state) => state.result.items.find((item) => item.stationId === state.selectedStationId) || null,
    currentCityConfig: (state) => getCityConfig(state.selectedCity),
    mapCenter: (state) => {
      const city = getCityConfig(state.selectedCity)
      return { lat: city.center[0], lng: city.center[1] }
    },
    mapMarkers: (state) => state.result.items.map((item) => ({
      id: item.stationId,
      lat: item.latitude,
      lng: item.longitude,
      title: item.name,
      type: 'recommendation',
      rank: item.rank
    }))
  },
  actions: {
    setQuery(query) {
      this.query = { ...this.query, ...query }
      this.algorithm = this.query.algorithm
    },
    selectStation(stationId) {
      this.selectedStationId = stationId
    },
    clearRecommendations() {
      this.result = emptyResult(this.query)
      this.selectedStationId = null
      this.selectedStationDetail = null
    },
    async changeCity(cityValue) {
      const city = getCityConfig(cityValue)
      this.selectedCity = city.value
      this.query = buildCityQuery(city.value, this.query)
      this.algorithm = this.query.algorithm
      this.clearRecommendations()
      await this.fetchStations(200, city.value)
      return this.query
    },
    async fetchRecommendations(payload = this.query) {
      this.loading = true
      try {
        const mergedPayload = { ...this.query, ...payload }
        this.setQuery(mergedPayload)
        const response = await getRecommendations(mergedPayload, mergedPayload.algorithm)
        this.result = adaptRecommendationResponse(response, mergedPayload)
        this.selectedStationId = this.result.items[0]?.stationId || null
        return this.result
      } finally {
        this.loading = false
      }
    },
    async fetchStations(limit = 50, city = this.selectedCity) {
      this.stationLoading = true
      try {
        const response = await getStations(limit, city)
        this.stations = response || []
        return this.stations
      } finally {
        this.stationLoading = false
      }
    },
    async fetchStationDetail(stationId) {
      if (!stationId) return null
      this.stationLoading = true
      try {
        const detail = await getStation(stationId)
        this.selectedStationDetail = detail
        this.selectedStationId = stationId
        return detail
      } finally {
        this.stationLoading = false
      }
    }
  }
})
