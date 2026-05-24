/// <reference types="vite/client" />

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}

declare module 'vue-clipboard3' {
  const useClipboard: () => {
    copy: (text: string) => Promise<void>
    isSupported: boolean
  }
  export default useClipboard
}
