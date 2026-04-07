import { defineStore } from 'pinia'
import {
  runExperiments,
  startExperiment,
  getExperimentStatus,
  submitFeedback
} from '../api/experiments'
import { adaptExperimentResponse } from '../utils/contracts'

export const useExperimentStore = defineStore('experiment', {
  state: () => ({
    comparisons: [],
    loading: false,
    feedbackSubmitting: false,
    latestFeedback: null,
    taskId: null,
    taskStatus: 'idle',
    progress: 0,
    currentGeneration: 0,
    totalGenerations: 50,
    pollingInterval: null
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
    async runNewExperiment(config) {
      try {
        const res = await startExperiment(config)
        this.taskId = res.task_id
        this.taskStatus = 'running'
        this.progress = 0
        this.currentGeneration = 0
        this.totalGenerations = config.generations
        this.startPolling()
        return res
      } catch (err) {
        this.taskStatus = 'error'
        throw err
      }
    },
    startPolling() {
      if (!this.taskId) return

      if (this.pollingInterval) clearInterval(this.pollingInterval)

      this.pollingInterval = setInterval(async () => {
        try {
          const res = await getExperimentStatus(this.taskId)
          this.progress = res.progress
          this.currentGeneration = res.current_generation
          this.totalGenerations = res.total_generations ?? this.totalGenerations
          this.taskStatus = res.status

          if (res.status === 'completed') {
            this.stopPolling()
            this.comparisons = adaptExperimentResponse(res.results)
          } else if (res.status === 'error') {
            this.stopPolling()
          }
        } catch (err) {
          this.stopPolling()
          this.taskStatus = 'error'
        }
      }, 1000)
    },
    stopPolling() {
      if (this.pollingInterval) {
        clearInterval(this.pollingInterval)
        this.pollingInterval = null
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
