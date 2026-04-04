import { defineStore } from 'pinia'
import { getRecommendations, getStations, getStation } from '../api/recommendation'
import { DEFAULT_QUERY, adaptRecommendationResponse } from '../utils/contracts'

export const useRecommendationStore = defineStore('recommendation', {
  state: () => ({
    query: { ...DEFAULT_QUERY },
    algorithm: DEFAULT_QUERY.algorithm,
    result: {
      userId: '',
      algorithm: 'nsga3',
      query: { ...DEFAULT_QUERY },
      items: []
    },
    selectedStationId: null,
    selectedStationDetail: null,
    stations: [],
    loading: false,
    stationLoading: false
  }),
  getters: {
    recommendations: (state) => state.result.items,
    selectedRecommendation: (state) => state.result.items.find((item) => item.stationId === state.selectedStationId) || null,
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
    async fetchStations(limit = 50) {
      this.stationLoading = true
      try {
        const response = await getStations(limit)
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
