import { fileURLToPath } from "node:url";

const baseURL = process.env.NUXT_APP_BASE_URL || "/";
const siteOrigin = process.env.SITE_ORIGIN || "https://kaisha-name.kurashina.jp";
const repositoryRoot = fileURLToPath(new URL("..", import.meta.url));

export default defineNuxtConfig({
  compatibilityDate: "2026-11-01",
  modules: ["@nuxt/ui", "@nuxt/content", "@nuxtjs/i18n"],
  seoFiles: { origin: siteOrigin, exclude: [] },
  css: ["~/assets/css/main.css"],
  devtools: { enabled: false },

  // A fixed port in this project's band (5300-5399) avoids clashes with other local projects.
  devServer: { port: 5300 },

  // The demos run the library's own analysis code with the shared rules in spec/rules.tsv,
  // so every result on the site is what the packages return.
  alias: {
    "#kaisha-core": fileURLToPath(new URL("../node/src/core.ts", import.meta.url)),
    // Examples import from "@kurashina-design/kaisha-name" like an application would.
    "@kurashina-design/kaisha-name": fileURLToPath(new URL("./app/lib/kaisha-name.ts", import.meta.url)),
  },

  vite: {
    server: { fs: { allow: [repositoryRoot] } },
  },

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
          langs: ["vue", "ts", "js", "python", "java", "xml", "json", "bash"],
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
      langs: ["vue", "ts", "js", "python", "java", "xml", "json", "bash"],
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

  nitro: {
    prerender: {
      crawlLinks: true,
      routes: ["/", "/ja", "/search/en.json", "/search/ja.json"],
      failOnError: true,
    },
  },
});
