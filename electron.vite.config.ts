import { resolve } from 'path'
import { defineConfig, externalizeDepsPlugin, bytecodePlugin } from 'electron-vite'
import AutoImport from 'unplugin-auto-import/vite'
import Components from 'unplugin-vue-components/vite'
import { ElementPlusResolver } from 'unplugin-vue-components/resolvers'
import vue from '@vitejs/plugin-vue'

const publicDir = resolve('resources')
const envDir = resolve('build')
export default defineConfig({
  main: {
    publicDir,
    plugins: [externalizeDepsPlugin(), bytecodePlugin()]
  },
  preload: {
    plugins: [externalizeDepsPlugin(), bytecodePlugin()]
  },
  renderer: {
    publicDir,
    envDir,
    envPrefix: 'RENDERER_',
    plugins: [
      vue(),
      AutoImport({
        // 自动导入 Vue 相关函数，如 ref, reactive, toRef 等
        imports: ['vue', 'vue-router', 'pinia'],

        // 自动导入 Element Plus 相关函数，如 ElMessage, ElMessageBox...
        resolvers: [ElementPlusResolver()],

        // 生成自动导入的类型声明文件，让 TS 和 VSCode 有智能提示
        dts: resolve(__dirname, 'src/auto-imports.d.ts'),

        // 解决 ESLint 报错：'ref' is not defined
        eslintrc: {
          enabled: true, // 开启
          filepath: './.eslintrc-auto-import.json' // 生成的文件路径
        }
      }),
      Components({
        // 自动扫描并注册 src/components 目录下的组件
        dirs: ['src/components'],

        // 解析 Element Plus 组件
        resolvers: [
          ElementPlusResolver({
            // 问题在这里 - 改为 'css' 避免使用旧的Sass API
            importStyle: 'css'
          })
        ],

        // 生成组件类型声明文件
        dts: resolve(__dirname, 'src/components.d.ts')
      })
    ],
    resolve: {
      alias: {
        '@renderer': resolve('src/renderer/src'),
        '@views': resolve('src/renderer/src/views'),
        '@utils': resolve('src/renderer/src/utils'),
        '@api': resolve('src/renderer/src/api'),
        '@components': resolve('src/renderer/src/components')
      }
    },
    server: {
      proxy: {
        '/api': {
          // target: 'https://dev-trfhelper.yunupay.com', //测试环境
          target: 'https://trfhelper.yunupay.com', //生产环境
          // target: 'http://192.168.1.35:8080',
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, '')
        }
      }
    }
  }
})
