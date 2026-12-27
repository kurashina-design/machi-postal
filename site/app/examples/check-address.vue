<script setup lang="ts">
const { t } = useI18n();

const input = ref(`100-0001,東京都,千代田区
060-0000,北海道,札幌市北区
498-0000,愛知県,弥富市
000-0000,東京都,港区`);

const { data: rows, error } = useAsyncData("demo-check-address", () => Promise.all(
  input.value.split("\n").filter((line) => line.trim()).map(async (line) => {
    const [code = "", prefecture, city] = line.split(",").map((value) => value.trim());
    const { lookup: entries } = await searchPostal(code);
    // A code can cover several cities, so one matching entry is enough.
    const matches = entries.some((entry) => entry.prefecture === prefecture && entry.city === city);
    return { code, status: matches ? "ok" : entries.length ? "mismatch" : "unknown" };
  }),
), { watch: [input] });

// Site helper: shows these values live next to the demo.
useDemoState({ rows });
</script>

<template>
  <div class="space-y-4">
    <UFormField
      :label="t('demo.examples.check-address.label')"
      :error="error ? t('demo.loadError') : undefined"
    >
      <UTextarea
        v-model="input"
        :rows="5"
        class="w-full font-mono"
      />
    </UFormField>
    <ul class="space-y-1.5 text-sm">
      <li
        v-for="(row, index) in rows"
        :key="index"
        class="flex items-center gap-2"
      >
        <UBadge
          :label="t(`demo.examples.check-address.${row.status}`)"
          :color="row.status === 'ok' ? 'success' : 'warning'"
          variant="subtle"
        />
        <code>{{ row.code }}</code>
      </li>
    </ul>
  </div>
</template>
