import { expect, test } from '@playwright/test'

// Installs a single catch-all API mock whose behaviour is driven by a mutable session
// object, so login / refresh / me / logout behave like the real backend across reloads.
async function installApiMock(page, initialRole = null) {
  const state = { role: initialRole }
  const userFor = (role) => ({
    id: role === 'admin' ? 1 : 99,
    email: role === 'admin' ? 'admin@nutraai.com' : 'customer@example.com',
    role,
    full_name: role === 'admin' ? 'NutraAI Administrator' : 'Customer User',
    date_joined: new Date().toISOString(),
  })
  const emptyCart = {
    items: [], item_count: 0, subtotal: 0, shipping_fee: 0, total: 0, free_shipping_remaining: 0,
  }
  await page.route('**/api/v1/**', async (route) => {
    const req = route.request()
    const url = req.url()
    const method = req.method()
    const json = (status, body) => route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) })

    if (url.includes('/auth/login/') && method === 'POST') {
      const body = req.postDataJSON() || {}
      const role = String(body.email || '').toLowerCase().includes('admin') ? 'admin' : 'customer'
      state.role = role
      return json(200, { access: 'mock-token', user: userFor(role) })
    }
    if (url.includes('/auth/refresh/')) {
      if (!state.role) return json(401, { detail: 'No refresh cookie' })
      return json(200, { access: 'mock-token' })
    }
    if (url.includes('/auth/logout/')) {
      state.role = null
      return json(204, {})
    }
    if (/\/me\/?$/.test(url)) {
      if (!state.role) return json(401, { detail: 'Not authenticated' })
      return json(200, userFor(state.role))
    }
    if (url.includes('/cart/')) return json(200, emptyCart)
    if (url.includes('/profile/')) return json(200, {})
    return json(200, {})
  })
  return state
}

test('customer refresh redirects to login and never auto-restores the session', async ({ page }) => {
  await installApiMock(page)
  await page.goto('/login')
  await page.locator('input[name="email"]').fill('customer@example.com')
  await page.locator('input[name="password"]').fill('CustomerPass123!')
  await page.getByRole('button', { name: /^log in$/i }).click()

  await expect(page).toHaveURL(/\/dashboard/)
  // Refresh must drop the customer session and return to the customer login page.
  await page.reload()
  await expect(page).toHaveURL(/\/login$/)
  await expect(page.getByRole('heading', { level: 1, name: 'Welcome back' })).toBeVisible()
})

test('remember me checked prefills the identifier after refresh (no password stored)', async ({ page }) => {
  await installApiMock(page)
  await page.goto('/login')
  await page.locator('input[name="email"]').fill('remembered@example.com')
  await page.locator('input[name="password"]').fill('CustomerPass123!')
  await page.locator('input[name="remember"]').check()
  await page.getByRole('button', { name: /^log in$/i }).click()
  await expect(page).toHaveURL(/\/dashboard/)

  await page.reload()
  await expect(page).toHaveURL(/\/login$/)
  await expect(page.locator('input[name="email"]')).toHaveValue('remembered@example.com')
  // No password/token may be persisted in web storage.
  const stored = await page.evaluate(() => JSON.stringify({ ...localStorage }))
  expect(stored).not.toContain('CustomerPass123!')
  expect(stored).not.toContain('mock-token')
})

test('remember me unchecked clears any previously saved identifier', async ({ page }) => {
  await installApiMock(page)
  await page.goto('/login')
  // Pre-seed a remembered identifier, then log in with Remember me unchecked.
  await page.evaluate(() => localStorage.setItem('nutraai.rememberedEmail', 'old@example.com'))
  await page.reload()
  await page.locator('input[name="email"]').fill('customer@example.com')
  await page.locator('input[name="remember"]').uncheck()
  await page.locator('input[name="password"]').fill('CustomerPass123!')
  await page.getByRole('button', { name: /^log in$/i }).click()
  await expect(page).toHaveURL(/\/dashboard/)

  await page.reload()
  await expect(page).toHaveURL(/\/login$/)
  await expect(page.locator('input[name="email"]')).toHaveValue('')
  const stored = await page.evaluate(() => localStorage.getItem('nutraai.rememberedEmail'))
  expect(stored).toBeNull()
})

test('admin credentials used on the customer login page are routed to the Admin Portal', async ({ page }) => {
  await installApiMock(page)
  await page.goto('/login')
  await page.locator('input[name="email"]').fill('admin@nutraai.com')
  await page.locator('input[name="password"]').fill('NutraAdmin#Secure2026!')
  await page.getByRole('button', { name: /^log in$/i }).click()

  await expect(page).toHaveURL(/\/admin/)
  await expect(page).not.toHaveURL(/\/dashboard/)
})

test('admin session is restored on refresh within the Admin Portal', async ({ page }) => {
  await installApiMock(page, 'admin')
  await page.goto('/admin/overview')
  // Admin path restores the session, so no redirect to /admin/login occurs.
  await expect(page).toHaveURL(/\/admin/)
  await expect(page).not.toHaveURL(/\/admin\/login/)
})

test('dashboard routes redirect to login when development preview mode is disabled', async ({ page }) => {
  for (const path of ['/dashboard', '/dashboard/overview', '/dashboard/orders/reference']) {
    await page.goto(path)
    await expect(page).toHaveURL(/\/login$/)
    await expect(page.getByRole('heading', { level: 1, name: 'Welcome back' })).toBeVisible()
    await expect(page.getByText('Development Preview – Sample Data', { exact: true })).toHaveCount(0)
  }
})

test('admin routes redirect unauthenticated users to /admin/login', async ({ page }) => {
  for (const path of ['/admin', '/admin/products', '/admin/inventory', '/admin/orders']) {
    await page.goto(path)
    await expect(page).toHaveURL(/\/admin\/login/)
    await expect(page.getByRole('heading', { level: 1, name: 'Admin Portal' })).toBeVisible()
  }
})

test('admin login page renders professional credentials form with toggle', async ({ page }) => {
  await page.goto('/admin/login')
  await expect(page.getByRole('heading', { level: 1, name: 'Admin Portal' })).toBeVisible()
  await expect(page.getByLabel(/administrator email/i).first()).toBeVisible()
  await expect(page.getByLabel(/^password$/i).first()).toBeVisible()
  await expect(page.getByRole('button', { name: /sign in to admin/i })).toBeVisible()

  // Password visibility toggle test
  const passwordInput = page.getByLabel(/^password$/i).first()
  await expect(passwordInput).toHaveAttribute('type', 'password')
  await page.getByRole('button', { name: /show password/i }).click()
  await expect(passwordInput).toHaveAttribute('type', 'text')
  await page.getByRole('button', { name: /hide password/i }).click()
  await expect(passwordInput).toHaveAttribute('type', 'password')
})

test('admin login rejects customer account and enforces admin role check', async ({ page }) => {
  // Mock login returning a normal customer account
  await page.route('**/api/v1/auth/login/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        access: 'mock-customer-token',
        user: {
          id: 99,
          email: 'customer@example.com',
          role: 'customer',
          full_name: 'Customer User',
          date_joined: new Date().toISOString(),
        },
      }),
    })
  })

  await page.route('**/api/v1/auth/logout/', async (route) => {
    await route.fulfill({ status: 204 })
  })

  await page.goto('/admin/login')
  await page.getByLabel(/administrator email/i).first().fill('customer@example.com')
  await page.getByLabel(/^password$/i).first().fill('CustomerPass123!')
  await page.getByRole('button', { name: /sign in to admin/i }).click()

  // Must show access denied and NOT navigate to /admin/products
  await expect(page.getByRole('alert')).toBeVisible()
  await expect(page.getByText(/access denied.*administrator privileges/i).first()).toBeVisible()
  await expect(page).toHaveURL(/\/admin\/login/)
})

test('admin login succeeds for authorized administrator and renders AdminLayout', async ({ page }) => {
  // Mock login returning an authorized admin account
  await page.route('**/api/v1/auth/login/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        access: 'mock-admin-token',
        user: {
          id: 1,
          email: 'admin@nutraai.com',
          role: 'admin',
          full_name: 'NutraAI Administrator',
          date_joined: new Date().toISOString(),
        },
      }),
    })
  })

  await page.goto('/admin/login')
  await page.getByLabel(/administrator email/i).first().fill('admin@nutraai.com')
  await page.getByLabel(/^password$/i).first().fill('NutraAdmin#Secure2026!')
  await page.getByRole('button', { name: /sign in to admin/i }).click()

  // Must navigate to /admin/products and render the AdminLayout
  await expect(page).toHaveURL(/\/admin\/products/)
  await expect(page.getByRole('heading', { level: 1, name: 'Product Catalogue' })).toBeVisible()
  await expect(page.getByRole('button', { name: /sign out/i })).toBeVisible()
})
