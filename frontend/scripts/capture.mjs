import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { chromium } from 'playwright-core'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const outputDir = path.resolve(__dirname, '../../docs/screenshots')
const baseUrl = process.env.APP_URL || 'http://127.0.0.1:8090'
const executablePath = process.env.EDGE_PATH || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'

fs.mkdirSync(outputDir, { recursive: true })

const browser = await chromium.launch({
  executablePath,
  headless: true,
  args: ['--disable-gpu', '--no-sandbox']
})

const errors = []

async function createPage(width, height) {
  const context = await browser.newContext({
    viewport: { width, height },
    deviceScaleFactor: 1
  })
  const page = await context.newPage()
  page.on('console', (message) => {
    if (message.type() === 'error') {
      errors.push(`console: ${message.text()}`)
    }
  })
  page.on('pageerror', (error) => errors.push(`pageerror: ${error.message}`))
  return { context, page }
}

async function login(page, username, password) {
  await page.goto(`${baseUrl}/#/login`, { waitUntil: 'networkidle' })
  await page.getByPlaceholder('请输入用户名').fill(username)
  await page.getByPlaceholder('请输入密码').fill(password)
  await page.getByRole('button', { name: '登录', exact: true }).click()
  await page.waitForURL(/#\/dashboard/)
  await page.waitForTimeout(3800)
}

async function screenshot(page, filename) {
  await page.screenshot({
    path: path.join(outputDir, filename),
    fullPage: false
  })
  console.log(`captured ${filename}`)
}

// 登录页与注册页
{
  const { context, page } = await createPage(1440, 1000)
  await page.goto(`${baseUrl}/#/login`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(500)
  await page.screenshot({ path: path.join(outputDir, '01-login.png'), fullPage: true })
  await page.goto(`${baseUrl}/#/register`, { waitUntil: 'networkidle' })
  await page.waitForTimeout(800)
  await page.screenshot({ path: path.join(outputDir, '02-register.png'), fullPage: true })
  await page.locator('.role-option').filter({ hasText: '维修人员' }).click()
  await page.waitForTimeout(400)
  await page.screenshot({ path: path.join(outputDir, '02b-register-worker.png'), fullPage: true })
  console.log('captured 01-login.png, 02-register.png, 02b-register-worker.png')
  await context.close()
}

// 管理员视角
{
  const { context, page } = await createPage(1440, 1250)
  await login(page, 'admin01', 'admin123')
  await page.waitForTimeout(1200)
  await screenshot(page, '03-admin-dashboard.png')

  await page.setViewportSize({ width: 1440, height: 1000 })
  await page.locator('a.nav-item').filter({ hasText: '账号管理' }).click()
  await page.waitForSelector('.el-table__row')
  await page.waitForTimeout(800)
  await screenshot(page, '04-account-management.png')

  await page.getByRole('button', { name: '新增账号', exact: true }).click()
  await page.waitForSelector('.el-dialog__footer')
  await page.waitForTimeout(1200)
  await screenshot(page, '05-create-account-dialog.png')
  await page.getByRole('button', { name: '取消', exact: true }).click()
  await context.close()
}

// 学生视角
{
  const { context, page } = await createPage(1440, 1250)
  await login(page, 'student01', 'student123')
  await screenshot(page, '06-student-dashboard.png')

  await page.locator('a.nav-item').filter({ hasText: '个人中心' }).click()
  await page.waitForSelector('.profile-main')
  await page.waitForTimeout(700)
  await screenshot(page, '07-profile.png')
  await context.close()
}

await browser.close()

if (errors.length) {
  console.error('Browser errors detected:')
  for (const error of errors) {
    console.error(error)
  }
  process.exitCode = 1
} else {
  console.log('capture completed without browser errors')
}
