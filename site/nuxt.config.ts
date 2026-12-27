import { readFileSync } from "node:fs";

const baseURL = process.env.NUXT_APP_BASE_URL || "/";
const siteOrigin = process.env.SITE_ORIGIN || "https://machi-postal.kurashina.jp";

// The version names the day Japan Post published the bundled data: 1.20261130.0.
const { version } = JSON.parse(readFileSync(new URL("../package.json", import.meta.url), "utf8"));
const [, year, month, day] = /^\d+\.(\d{4})(\d\d)(\d\d)\./.exec(version)!;
const variables: Record<string, string> = {
  "%version%": version,
  "%date%": `${year}-${month}-${day}`,
  "%date_en%": new Date(`${year}-${month}-${day}T00:00:00Z`)
    .toLocaleDateString("en-US", { dateStyle: "long", timeZone: "UTC" }),
  "%date_ja%": `${year}年${Number(month)}月${Number(day)}日`,
};

export default defineNuxtConfig({
  compatibilityDate: "2026-11-01",
  modules: ["@nuxt/ui", "@nuxt/content", "@nuxtjs/i18n"],
  seoFiles: { origin: siteOrigin, exclude: [] },
  css: ["~/assets/css/main.css"],
  devtools: { enabled: false },

  // A fixed port in this project's band (5800-5899) avoids clashes with other local projects.
  devServer: { port: 5800 },

  app: {
    head: {
      link: [{ rel: "icon", type: "image/svg+xml", href: `${baseURL}favicon.svg` }],
    },
  },

  ui: {
    fonts: false,
  },

  icon: {
    serverBundle: { collections: ["lucide", "simple-icons"] },
    clientBundle: { scan: true },
  },

  content: {
    experimental: { sqliteConnector: "native" },
    build: {
      markdown: {
        highlight: {
          theme: { default: "github-light", dark: "github-dark" },
          langs: ["vue", "ts", "tsx", "js", "python", "java", "xml", "json", "bash"],
        },
      },
    },
  },

  // Runtime highlighting for the example sources rendered with <MDC>.
  mdc: {
    highlight: {
      // MDC highlights through this route. During `nuxt generate` the result is stored in the page payload.
      noApiRoute: false,
      theme: { default: "github-light", dark: "github-dark" },
      langs: ["vue", "ts", "tsx", "js", "python", "java", "xml", "json", "bash"],
    },
  },

  i18n: {
    baseUrl: siteOrigin,
    defaultLocale: "en",
    strategy: "prefix_except_default",
    detectBrowserLanguage: false,
    locales: [
      { code: "en", language: "en", name: "English", file: "en.json" },
      { code: "ja", language: "ja", name: "日本語", file: "ja.json" },
    ],
  },

  hooks: {
    // The pages state the version and the date of the data in this repository.
    "content:file:beforeParse": ({ file }) => {
      for (const [name, value] of Object.entries(variables)) file.body = file.body.replaceAll(name, value);
    },
  },

  runtimeConfig: { public: { version, dataDate: variables["%date%"] } },

  nitro: {
    prerender: {
      crawlLinks: true,
      routes: ["/", "/ja", "/search/en.json", "/search/ja.json"],
      failOnError: true,
    },
  },
});
