<template>
    <b-container style="min-height: 500px; width:1000px;">
        <!-- Top Toolbar: Filters on the Left, Bulk Download on the Right -->
        <div class="d-flex flex-wrap justify-content-between align-items-end gap-3 mb-3">
            <!-- Left: Scenario Dropdown & Date Range -->
            <div class="d-flex flex-wrap align-items-end gap-2">
                <div>
                    <label class="form-label small fw-semibold text-body-secondary mb-1">Scenario</label>
                    <b-form-select
                        v-model="selectedScenario"
                        :options="scenarios"
                        size="sm"
                        style="min-width: 170px;"
                    />
                </div>

                <div>
                    <label class="form-label small fw-semibold text-body-secondary mb-1">From</label>
                    <b-form-input v-model="startDate" type="date" size="sm" />
                </div>

                <div>
                    <label class="form-label small fw-semibold text-body-secondary mb-1">To</label>
                    <b-form-input v-model="endDate" type="date" size="sm" />
                </div>
            </div>

            <!-- Right: Bulk Action Buttons (Delete + Download) -->
            <div class="d-flex align-items-center gap-2">
            <b-button
                variant="outline-danger"
                size="sm"
                class="px-3 py-2 fw-semibold d-flex align-items-center gap-2"
                :disabled="selectedIds.length === 0 || deleting"
                @click="deleteSelected"
            >
                <font-awesome-icon :icon="['fas', 'trash']" />
                <span>
                {{ selectedIds.length > 0 ? `Delete Selected (${selectedIds.length})` : 'Delete' }}
                </span>
            </b-button>

            <b-button
                variant="success"
                size="sm"
                class="px-3 py-2 fw-semibold d-flex align-items-center gap-2"
                :disabled="selectedIds.length === 0 || downloading"
                @click="downloadSelected"
            >
                <font-awesome-icon :icon="['fas', 'download']" />
                <span>
                {{ selectedIds.length > 0 ? `Download Selected (${selectedIds.length})` : 'Download CSV' }}
                </span>
            </b-button>
            </div>

        </div>
        <b-card no-body  style="max-width: 1000px;">
            <b-Table
                striped
                hover
                bordered
                sticky-header
                :items="items"
                :fields="fields"
                responsive
            >
      
                <template #head(selected)>
                    <b-form-checkbox
                    :model-value="allSelected"
                    :indeterminate="indeterminate"
                    @update:model-value="toggleAll"
                    aria-label="Select or deselect all rows"
                    />
                </template>

                <template #cell(selected)="data">
                    <b-form-checkbox
                    v-model="selectedIds"
                    :value="data.item.id"
                    aria-label="Select row"
                    />
                </template>

                <template #cell(started_at)="data">
                <a
                    href="#"
                    class="text-primary text-decoration-underline"
                    @click.prevent="goToTestGraph(data.item)"
                >
                    {{ formatTimestamp(data.value) }}
                </a>
                </template>
        </b-Table>
        </b-card>
    </b-container>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter } from 'vue-router';
import endpoints from '../services/endpoints';

const router = useRouter();
const isLoading = ref(true);
const downloading = ref(false);
const selectedIds = ref([]);
const selectedScenario = ref('');
const startDate = ref('');
const endDate = ref('');
const scenarios = ref([{ value: '', text: 'All Scenarios' }]);

const fields = ref([
  { key: 'selected', label: '' },
  { key: 'started_at', label: 'Timestamp', sortable: true },
  { key: 'scenario', label: 'Scenario' },
  { key: 'name', label: 'Test Name', sortable: true },
  { key: 'is_active', label: 'Is Active Test' },
]);
const items = ref([])

const allSelected = computed(() => {
  return items.value.length > 0 && selectedIds.value.length === items.value.length;
});

const indeterminate = computed(() => {
  return selectedIds.value.length > 0 && selectedIds.value.length < items.value.length;
});

const toggleAll = () => {
  if (allSelected.value) {
    deselectAll();
  } else {
    selectedIds.value = items.value.map(item => item.id);
  }
};

const deselectAll = () => {
  selectedIds.value = [];
};

const formatTimestamp = (isoString) => {
  return new Date(isoString).toLocaleString();
};

const goToTestGraph = (row) => {
  router.push({
    name: 'test_review',
    params: { id: row.id }
  });
};
async function loadRuns() {
  isLoading.value = true
  selectedIds.value = [] // Clear checkboxes when rows change
  try {
    const params = {}
    if (selectedScenario.value) params.scenario = selectedScenario.value
    if (startDate.value) params.start_date = startDate.value
    if (endDate.value) params.end_date = endDate.value

    const response = await endpoints.getTests(params)
    items.value = response.data
  } catch (err) {
    console.error('Failed to load test runs:', err)
  } finally {
    isLoading.value = false
  }
}
watch([selectedScenario, startDate, endDate], () => {
  loadRuns()
})
async function deleteSelected() {
  if (selectedIds.value.length === 0) return
  if (!confirm(`Delete ${selectedIds.value.length} selected test run(s)?`)) return

  deleting.value = true
  try {
    await Promise.all(selectedIds.value.map((id) => endpoints.deleteTestRun(id)))
    items.value = items.value.filter((item) => !selectedIds.value.includes(item.id))
    selectedIds.value = []
  } catch (err) {
    console.error('Failed to delete selected runs:', err)
  } finally {
    deleting.value = false
  }
}


async function downloadSelected() {
  if (selectedIds.value.length === 0) return
  downloading.value = true
  try {
    const response = await endpoints.exportTestsCsv(selectedIds.value)
    const isZip = response.headers['content-type']?.includes('zip')
    const filename = isZip ? 'telemetry_runs.zip' : `telemetry_run_${selectedIds.value[0]}.csv`

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  } catch (err) {
    console.error('Failed to export CSV/ZIP:', err)
  } finally {
    downloading.value = false
  }
}
onMounted(async () => {
  try {
    const [scenarioRes, runsRes] = await Promise.all([
      endpoints.getScenarios(),
      endpoints.getTests()
    ])

    scenarios.value = [
      { value: '', text: 'All Scenarios' },
      ...scenarioRes.data
    ]
    items.value = runsRes.data
  } catch (err) {
    console.error('Failed to initialize history data:', err)
  } finally {
    isLoading.value = false
  }
})

</script>