<template>
  <div ref="mapContainer" class="map-container"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import L from 'leaflet'

const props = defineProps({
  markers: {
    type: Array,
    default: () => []
  },
  center: {
    type: Object,
    default: () => ({ lat: 39.9042, lng: 116.4074 })
  }
})

const mapContainer = ref(null)
const map = ref(null)
const markerLayers = ref([])
const router = useRouter()

const initMap = () => {
  if (!mapContainer.value) return

  map.value = L.map(mapContainer.value).setView([props.center.lat, props.center.lng], 12)

  const amapUrl = 'https://webrd0{s}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}'
  const osmUrl = 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'

  const tileLayer = L.tileLayer(amapUrl, {
    subdomains: ['1', '2', '3', '4'],
    attribution: '© 高德地图',
    maxZoom: 19
  })

  tileLayer.once('tileerror', () => {
    console.warn('高德地图瓦片加载失败，降级使用 OpenStreetMap')
    if (map.value && map.value.attributionControl) {
      map.value.attributionControl.removeAttribution('© 高德地图')
      map.value.attributionControl.addAttribution('© OpenStreetMap contributors')
    }
    tileLayer.setUrl(osmUrl)
    tileLayer.options.subdomains = 'abc'
  })

  tileLayer.addTo(map.value)
}

const clearMarkers = () => {
  markerLayers.value.forEach(marker => {
    if (map.value) {
      map.value.removeLayer(marker)
    }
  })
  markerLayers.value = []
}

const renderMarkers = () => {
  if (!map.value) return

  clearMarkers()

  if (props.markers.length === 0) return

  const bounds = L.latLngBounds()

  props.markers.forEach((marker) => {
    const { lat, lng, title, rank, id } = marker

    const iconHtml = `
      <div class="custom-marker rank-${rank}">
        <div class="marker-icon">${rank}</div>
      </div>
    `

    const customIcon = L.divIcon({
      html: iconHtml,
      className: 'custom-marker-container',
      iconSize: [30, 30],
      iconAnchor: [15, 30]
    })

    const markerLayer = L.marker([lat, lng], { icon: customIcon })
      .addTo(map.value)
      .bindPopup(`
        <div class="marker-popup">
          <h4>${title}</h4>
          <p>排名: #${rank}</p>
          <button onclick="window.handleMarkerClick('${id}')">查看详情</button>
        </div>
      `)

    markerLayer.on('click', () => {
      router.push(`/recommendation/${id}`)
    })

    markerLayers.value.push(markerLayer)
    bounds.extend([lat, lng])
  })

  if (props.markers.length > 0) {
    map.value.fitBounds(bounds, { padding: [50, 50] })
  }
}

const updateCenter = () => {
  if (map.value && props.center) {
    map.value.setView([props.center.lat, props.center.lng], 12)
  }
}

window.handleMarkerClick = (id) => {
  router.push(`/recommendation/${id}`)
}

onMounted(() => {
  initMap()
  renderMarkers()
})

onUnmounted(() => {
  if (map.value) {
    map.value.remove()
    map.value = null
  }
  window.handleMarkerClick = null
})

watch(() => props.markers, () => {
  renderMarkers()
}, { deep: true })

watch(() => props.center, () => {
  updateCenter()
}, { deep: true })
</script>

<style scoped>
.map-container {
  width: 100%;
  height: 100%;
  min-height: 500px;
  border-radius: 8px;
  overflow: hidden;
}

:global(.custom-marker-container) {
  background: transparent !important;
  border: none !important;
}

:global(.custom-marker) {
  position: relative;
  width: 30px;
  height: 30px;
}

:global(.marker-icon) {
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #409eff;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 14px;
  border: 2px solid white;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
}

:global(.rank-1 .marker-icon) {
  background: #f56c6c;
  transform: scale(1.2);
}

:global(.rank-2 .marker-icon) {
  background: #e6a23c;
  transform: scale(1.1);
}

:global(.rank-3 .marker-icon) {
  background: #67c23a;
}

:global(.marker-popup) {
  text-align: center;
  padding: 8px;
}

:global(.marker-popup h4) {
  margin: 0 0 8px 0;
  font-size: 14px;
}

:global(.marker-popup p) {
  margin: 0 0 8px 0;
  color: #666;
}

:global(.marker-popup button) {
  background: #409eff;
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
}
</style>
