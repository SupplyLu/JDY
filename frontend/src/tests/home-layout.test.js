import { describe, it, expect } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

describe('Home mobile city switch', () => {
  it('keeps a mobile-visible city selector outside the hidden header actions region', () => {
    const source = readFileSync(resolve('src/views/Home.vue'), 'utf-8')

    expect(source).toContain('class="mobile-city-switch"')
    expect(source).toContain('@media (max-width: 768px)')
    expect(source).toContain('.mobile-city-switch')
  })
})
