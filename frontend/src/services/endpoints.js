import apiClient from './axios';

export default {

  login(data) {
    return apiClient.post("api/login/",data);
  },

  register(data) {
    return apiClient.post("api/register/",data);
  },

  demo(data) {
    return apiClient.post("api/demo/",data);
  },

  getSoftwareVersion(){
    return apiClient.get("api/version/");
  },

  logout() {
    return apiClient.post("api/logout/", {});
  },

  getDeviceConfig(){
    return apiClient.get("api/devices/config/")

  },

  patchDeviceConfig(payload){
    return apiClient.patch("api/devices/config/", payload)
  },

  sendWifiCredentials(payload) {
    return apiClient.post("api/devices/wifi/", payload)
  },

  getDeviceStatus(){
    return apiClient.get("api/devices/status/")

  },

  getScenarios(){
    return apiClient.get("api/telemetry/scenarios/")

  },

  getTests(params = {}) {
    return apiClient.get("api/telemetry/runs/", { params })
  },

  deleteTestRun(id) {
    return apiClient.delete(`/api/telemetry/runs/${id}/`)
  },

  startTestRun(payload) {
    return apiClient.post("api/telemetry/runs/", payload)
  },

  stopTestRun(id) {
    return apiClient.patch(`api/telemetry/runs/${id}/`, { is_active: false })
  },
    
  exportCSV(payload) {
    return apiClient.post("api/telemetry/export-csv//", payload)
  },

  getTestDetail(id) {
    return apiClient.get(`api/telemetry/runs/${id}/`)
  },

  exportTestsCsv(runIds) {
    return apiClient.post(
      "api/telemetry/export-csv/",
      { run_ids: runIds },
      { responseType: "blob" }
    )
  },

}