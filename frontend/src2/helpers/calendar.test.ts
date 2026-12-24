import { afterEach, describe, expect, it, vi } from 'vitest'
import session from '../session'
import dayjs from './dayjs'
import { calendarSpanFilter, endOfPeriod, jalaliPeriodRange, resolvePersianSpan, shiftPeriods, startOfPeriod } from './calendar'

vi.mock('frappe-ui', async () => ({
	dayjs: (await import('dayjs')).default,
	call: () => Promise.resolve(),
}))

const locale = session.user.locale
afterEach(() => { session.user.locale = locale })

describe('Jalali filter periods', () => {
	// @feature query.jalali-grain
	it('resolves a Persian month to canonical Gregorian endpoints', () => {
		expect(jalaliPeriodRange('2026-03-20', 'month')).toEqual(['2026-02-20', '2026-03-20'])
		expect(resolvePersianSpan('last 1 month', '2026-03-20')).toEqual([
			'2026-01-21',
			'2026-02-19',
		])
	})

	// @feature query.jalali-grain
	it('uses Asia/Tehran when a datetime crosses midnight into Farvardin', () => {
		const instant = new Date('2026-03-20T20:30:00Z')
		expect(jalaliPeriodRange(instant, 'month')).toEqual(['2026-03-21', '2026-04-20'])
		expect(jalaliPeriodRange(instant, 'year')).toEqual(['2026-03-21', '2027-03-20'])
	})

	// @feature query.jalali-grain
	it('covers the current Jalali quarter and leaves fiscal spans site-defined', () => {
		expect(resolvePersianSpan('current quarter', '2026-03-20')).toEqual([
			'2025-12-22',
			'2026-03-20',
		])
		expect(resolvePersianSpan('fiscal year to date', '2026-03-20')).toBeUndefined()
	})

	// @feature query.jalali-grain
	it('keeps relative filters dynamic in every locale', () => {
		for (const locale of ['fa-IR', 'fa_IR', 'en-US']) {
			expect(calendarSpanFilter('current month', locale, '2026-03-20')).toEqual({
				operator: 'within',
				value: { span: 'current month', anchor: '2026-03-20' },
			})
		}
	})

	// @feature query.jalali-grain
	it('uses Jalali boundaries and clamps shifted dates in Persian', () => {
		session.user.locale = 'fa-IR'
		const date = dayjs('2026-09-22')
		expect(startOfPeriod(date, 'month').format('YYYY-MM-DD')).toBe('2026-08-23')
		expect(endOfPeriod(date, 'month').format('YYYY-MM-DD')).toBe('2026-09-22')
		expect(startOfPeriod(date, 'quarter').format('YYYY-MM-DD')).toBe('2026-06-22')
		expect(shiftPeriods(date, 'month', 1).format('YYYY-MM-DD')).toBe('2026-10-22')
	})
})
