import { afterEach, describe, expect, it } from 'vitest'
import session from '../session'
import { getAxisDate, getFormattedDate } from './helpers'

const initialLocale = session.user.locale
const initialFiscalYearStart = session.site.fiscal_year_start

afterEach(() => {
	session.user.locale = initialLocale
	session.site.fiscal_year_start = initialFiscalYearStart
})

describe('localized chart date labels', () => {
	// @feature charts.x-axis
	it('labels a Jalali month by its own dates in Persian', () => {
		session.user.locale = 'fa-IR'
		expect(getAxisDate('2026-08-23', 'month')).toContain('1405')
		const label = getFormattedDate('2026-08-23', 'month')
		expect(label).toContain('شهریور')
		expect(label).toContain('31')
		expect(label).not.toContain('مهر')
		const quarter = getFormattedDate('2026-09-23', 'quarter')
		expect(quarter).toContain('مهر')
		expect(quarter).toContain('آذر')
	})

	// @feature charts.x-axis
	it('keeps the Gregorian month label in English', () => {
		session.user.locale = 'en-US'
		expect(getAxisDate('2026-03-01', 'month')).toBe('Mar 2026')
	})

	// @feature charts.x-axis
	it('displays Jalali years for fiscal-year chart labels in Persian', () => {
		session.user.locale = 'fa-IR'
		session.site.fiscal_year_start = '1995-04-01'
		const label = getFormattedDate('2026-03-01', 'fiscal_year')
		expect(label).toContain('1404')
		expect(label).toContain('1405')
	})

	// @feature charts.x-axis
	it('preserves the existing Gregorian fiscal-year label in English', () => {
		session.user.locale = 'en-US'
		session.site.fiscal_year_start = '1995-04-01'
		expect(getFormattedDate('2026-03-01', 'fiscal_year')).toBe('FY 2025-26')
	})
})
