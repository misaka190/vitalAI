/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the VitalAI model service. Defaults to http://127.0.0.1:7891. */
  readonly VITE_MODEL_SERVICE_URL?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
