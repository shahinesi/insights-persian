import { copyFileSync, existsSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

const source = process.env.FRAPPE_UI_CHART_HELPERS_SOURCE

if (source) {
  if (!existsSync(source)) {
    throw new Error(`Pinned Frappe UI chart helper is missing: ${source}`)
  }

  const destination = fileURLToPath(
    new URL('../node_modules/frappe-ui/experimental/Charts/helpers.ts', import.meta.url),
  )
  copyFileSync(source, destination)
}
