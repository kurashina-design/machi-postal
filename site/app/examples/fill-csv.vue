<script setup lang="ts">
const { t } = useI18n();

const input = ref(`id,postal_code
1,1000001
2,０６０－０８１０
3,011-0951
4,0000000`);

const { data: output, error } = useAsyncData("demo-fill-csv", async () => {
  const [, ...rows] = input.value.trim().split("\n");
  const lines = await Promise.all(rows.map(async (row) => {
    const [id = "", code = ""] = row.split(",");
    const { autocomplete: address } = await searchPostal(code);
    const { prefecture = "", city = "", town = "" } = address ?? {};
    return [id, code, prefecture, city, town, address ? address.emptyReason ?? "" : "not_found"].join(",");
  }));
  return ["id,postal_code,prefecture,city,town,note", ...lines].join("\n");
}, { watch: [input] });

// Site helper: shows these values live next to the demo.
useDemoState({ toCheck: () => output.value?.split("\n").slice(1).filter((line) => !line.endsWith(",")).length });
</script>

<template>
  <div class="space-y-4">
    <UFormField
      :label="t('demo.examples.fill-csv.in')"
      :error="error ? t('demo.loadError') : undefined"
    >
      <UTextarea
        v-model="input"
        :rows="6"
        class="w-full font-mono"
      />
    </UFormField>
    <div>
      <p class="mb-1 text-sm font-medium">
        {{ t('demo.examples.fill-csv.out') }}
      </p>
      <pre class="overflow-x-auto rounded-md bg-elevated p-3 text-sm">{{ output }}</pre>
    </div>
  </div>
</template>
