import axios from 'axios'
import { ElMessage } from 'element-plus'

const amapHttp = axios.create({
  baseURL: 'https://restapi.amap.com/v3',
  timeout: 10000
})

/**
 * 高德地理编码：地址转经纬度
 * @param {string} address - 地址字符串，如"北京南站"
 * @returns {Promise<{longitude: number, latitude: number} | null>}
 */
export const geocode = async (address) => {
  const key = import.meta.env.VITE_AMAP_KEY
  if (!key) {
    ElMessage.warning('未配置高德地图 Key，已降级为手动输入坐标')
    return null
  }

  try {
    const res = await amapHttp.get('/geocode/geo', {
      params: { address, key }
    })

    if (res.data && res.data.status === '1' && res.data.geocodes.length > 0) {
      const location = res.data.geocodes[0].location.split(',')
      return {
        longitude: parseFloat(location[0]),
        latitude: parseFloat(location[1])
      }
    }
    ElMessage.warning('未找到该地址，请手动检查或输入坐标')
    return null
  } catch (error) {
    console.error('[Amap Geocode Error]', error)
    ElMessage.warning('地址解析服务不可用，已降级')
    return null
  }
}

/**
 * 逆地理编码：经纬度转地址
 * @param {number} longitude - 经度
 * @param {number} latitude - 纬度
 * @returns {Promise<string | null>}
 */
export const reverseGeocode = async (longitude, latitude) => {
  const key = import.meta.env.VITE_AMAP_KEY
  if (!key) {
    return null
  }

  try {
    const res = await amapHttp.get('/geocode/regeo', {
      params: { location: `${longitude},${latitude}`, key }
    })

    if (res.data && res.data.status === '1' && res.data.regeocode) {
      return res.data.regeocode.formatted_address
    }
    return null
  } catch (error) {
    console.error('[Amap Reverse Geocode Error]', error)
    return null
  }
}
