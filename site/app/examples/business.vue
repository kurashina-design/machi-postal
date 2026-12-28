<script setup lang="ts">
const { t } = useI18n();

const code = ref("060-8621");
const { data, error } = useAsyncData("demo-business", () => searchPostal(code.value), { watch: [code] });
const businesses = computed(() => (data.value?.lookup ?? []).filter((entry) => entry.businessName !== null));

// Site helper: shows these values live next to the demo.
useDemoState({ lookup: () => data.value?.lookup });
</script>

<template>
  <div class="space-y-4">
    <UFormField
      :label="t('demo.code')"
      :help="t('demo.examples.business.help')"
      :error="error ? t('demo.loadError') : undefined"
    >
      <UInput
        v-model="code"
        class="w-full"
        inputmode="numeric"
        autocomplete="off"
      />
    </UFormField>
    <ul
      v-if="businesses.length"
      class="space-y-3 text-sm"
    >
      <li
        v-for="(entry, index) in businesses"
        :key="index"
      >
        <p class="font-medium text-highlighted">
          {{ entry.businessName }}
        </p>
        <p class="text-muted">
          {{ entry.prefecture }}{{ entry.city }}{{ entry.town }}{{ entry.street }}
        </p>
      </li>
    </ul>
    <p
      v-else
      class="text-sm text-muted"
    >
      {{ t('demo.examples.business.none') }}
    </p>
  </div>
</template>
