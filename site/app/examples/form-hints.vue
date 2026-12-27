<script setup lang="ts">
const { t } = useI18n();

const code = ref("441-1324");
const { data, error } = useAsyncData("demo-form-hints", () => searchPostal(code.value), { watch: [code] });

const hint = computed(() => {
  const address = data.value?.autocomplete;
  return t(`demo.examples.form-hints.${address ? address.emptyReason ?? "filled" : "not_found"}`);
});
const original = computed(() => (data.value?.autocomplete?.emptyReason === "multiple_towns"
  ? data.value.lookup.map((entry) => entry.town)
  : []));

// Site helper: shows these values live next to the demo.
useDemoState({ autocomplete: () => data.value?.autocomplete, lookup: () => data.value?.lookup });
</script>

<template>
  <div class="space-y-4">
    <UFormField
      :label="t('demo.code')"
      :help="t('demo.examples.form-hints.help')"
      :error="error ? t('demo.loadError') : undefined"
    >
      <UInput
        v-model="code"
        class="w-full"
        inputmode="numeric"
        autocomplete="off"
      />
    </UFormField>
    <UAlert
      color="primary"
      variant="subtle"
      icon="i-lucide-info"
      :title="hint"
      :description="original.length ? t('demo.examples.form-hints.original', { text: original.join(' / ') }) : undefined"
    />
  </div>
</template>
