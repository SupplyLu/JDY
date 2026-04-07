import { defineStore } from 'pinia'
import { runExperiments, submitFeedback } from '../api/experiments'
import { adaptExperimentResponse } from '../utils/contracts'

export const useExperimentStore = defineStore('experiment', {
  state: () => ({
    comparisons: [],
    loading: false,
    feedbackSubmitting: false,
    latestFeedback: null
  }),
  actions: {
    async fetchComparisons(limit = 50, generations = 5) {
      this.loading = true
      try {
        const response = await runExperiments(limit, generations)
        this.comparisons = adaptExperimentResponse(response)
        return this.comparisons
      } finally {
        this.loading = false
      }
    },
    async sendFeedback(payload) {
      this.feedbackSubmitting = true
      try {
        const response = await submitFeedback(payload)
        this.latestFeedback = response
        return response
      } finally {
        this.feedbackSubmitting = false
      }
    }
  }
})
