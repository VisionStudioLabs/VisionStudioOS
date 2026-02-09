<template>
  <div id="app" class="app-container">
    <header class="app-header">
      <h1>{{ featureName }}</h1>
      <div v-if="loading" class="loading">Loading...</div>
      <div v-else-if="error" class="error">Error: {{ error }}</div>
      <div v-else class="data-display">
        <pre>{{ JSON.stringify(data, null, 2) }}</pre>
      </div>
    </header>
  </div>
</template>

<script>
export default {
  name: 'App',
  data() {
    return {
      featureName: 'FEAT-TEST-003-scaling',
      data: null,
      loading: true,
      error: null
    }
  },
  mounted() {
    this.fetchData()
  },
  methods: {
    async fetchData() {
      try {
        const response = await fetch('http://localhost:8000/api/data')
        this.data = await response.json()
        this.loading = false
      } catch (err) {
        this.error = err.message
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.app-container {
  text-align: center;
  padding: 20px;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.app-header {
  color: white;
}

h1 {
  font-size: 2.5rem;
  margin-bottom: 2rem;
}

.loading, .error {
  font-size: 1.5rem;
  color: white;
}

.data-display {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 10px;
  padding: 20px;
  margin: 20px auto;
  max-width: 600px;
}

pre {
  text-align: left;
  color: white;
}
</style>
