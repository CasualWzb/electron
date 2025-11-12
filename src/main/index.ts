import { app, shell, BrowserWindow, ipcMain, globalShortcut } from 'electron'
import { join } from 'path'
import { electronApp, optimizer, is } from '@electron-toolkit/utils'
import icon from '../../resources/icon.png?asset'
import { spawn } from 'child_process'
import { autoUpdater } from 'electron-updater'

function createWindow(): void {
  // Create the browser window.
  const mainWindow = new BrowserWindow({
    show: false,
    autoHideMenuBar: true,
    fullscreen: true,
    frame: false,
    ...(process.platform === 'linux' ? { icon } : {}),
    webPreferences: {
      preload: join(__dirname, '../preload/index.js'),
      sandbox: false
    }
  })
  globalShortcut.register('Escape', () => {
    const isFullScreen = mainWindow.isFullScreen()
    if (isFullScreen) {
      mainWindow.setFullScreen(false)
    } else {
      mainWindow.setFullScreen(true)
    }
  })
  mainWindow.on('ready-to-show', () => {
    mainWindow.show()
  })

  mainWindow.webContents.setWindowOpenHandler((details) => {
    shell.openExternal(details.url)
    return { action: 'deny' }
  })

  // HMR for renderer base on electron-vite cli.
  // Load the remote URL for development or the local html file for production.
  if (is.dev && process.env['ELECTRON_RENDERER_URL']) {
    mainWindow.loadURL(process.env['ELECTRON_RENDERER_URL'])
  } else {
    mainWindow.loadFile(join(__dirname, '../renderer/index.html'))
  }
  // 执行脚本
  ipcMain.handle('run-script', async (event, args) => {
    let pythonScriptPath
    if (app.isPackaged) {
      pythonScriptPath = join(
        process.resourcesPath,
        'app.asar.unpacked/resources/autoOpenOrder/main.py'
      )
    } else {
      // 开发环境下的路径
      pythonScriptPath = 'resources/autoOpenOrder/main.py'
      Object.defineProperty(app, 'isPackaged', {
        get: () => true
      })
      autoUpdater.forceDevUpdateConfig = true
      autoUpdater.updateConfigPath = join(__dirname, '../../dev-app-update.yml')
    }
    const pythonProcess = spawn('python', [pythonScriptPath, args])
    // 将 stdout 按 UTF-8 字符串处理，避免在渲染端收到 Uint8Array
    pythonProcess.stdout.setEncoding('utf8')

    // 将连续输出按行切分并逐条发送；每行若是 JSON 则解析为对象
    let stdoutBuf = ''
    pythonProcess.stdout.on('data', (chunk: string) => {
      stdoutBuf += chunk
      let idx: number
      while ((idx = stdoutBuf.indexOf('\n')) >= 0) {
        const line = stdoutBuf.slice(0, idx).trim()
        stdoutBuf = stdoutBuf.slice(idx + 1)
        if (!line) continue
        let payload: unknown = line
        try {
          payload = JSON.parse(line)
        } catch {
          // 非 JSON 文本，按原字符串发送
        }
        mainWindow.webContents.send('python-call-back', payload)
      }
    })

    // 监听错误信息
    pythonProcess.stderr.on('data', (data) => {
      console.error(`Python 错误: ${data}`)
    })

    // 监听进程结束
    pythonProcess.on('close', (code) => {
      console.log(`Python 进程退出，代码: ${code}`)
    })
  })
}
// This method will be called when Electron has finished
// initialization and is ready to create browser windows.
// Some APIs can only be used after this event occurs.
app.whenReady().then(() => {
  // Set app user model id for windows
  electronApp.setAppUserModelId('com.electron')

  // Default open or close DevTools by F12 in development
  // and ignore CommandOrControl + R in production.
  // see https://github.com/alex8088/electron-toolkit/tree/master/packages/utils
  app.on('browser-window-created', (_, window) => {
    optimizer.watchWindowShortcuts(window)
  })

  // IPC test
  ipcMain.on('ping', () => console.log('pong'))
  createWindow()

  app.on('activate', function () {
    // On macOS it's common to re-create a window in the app when the
    // dock icon is clicked and there are no other windows open.
    if (BrowserWindow.getAllWindows().length === 0) createWindow()
  })
})

// Quit when all windows are closed, except on macOS. There, it's common
// for applications and their menu bar to stay active until the user quits
// explicitly with Cmd + Q.
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

// In this file you can include the rest of your app"s specific main process
// code. You can also put them in separate files and require them here.
