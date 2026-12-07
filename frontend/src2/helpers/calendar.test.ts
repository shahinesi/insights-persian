import { describe, expect, it, vi } from 'vitest'
import {
	calendarSpanFilter,
	jalaliPeriodRange,
	resolvePersianSpan,
	shiftJalaliCalendarMonth,
} from './calendar'

vi.mock('frappe-ui', async () => ({
	dayjs: (await import('dayjs')).default,
	call: () => Promise.resolve(),
}))

describe('Jalali filter periods', () => {
	it('moves across Esfand/Farvardin through jalaali-js', () => {
		expect(shiftJalaliCalendarMonth(1404, 12, 1)).toEqual({ year: 1405, month: 1 })
		expect(shiftJalaliCalendarMonth(1405, 1, -1)).toEqual({ year: 1404, month: 12 })
	})

	it('resolves a Persian month to canonical Gregorian endpoints', () => {
		expect(jalaliPeriodRange('2026-03-20', 'month')).toEqual(['2026-02-20', '2026-03-20'])
		expect(resolvePersianSpan('last 1 month', '2026-03-20')).toEqual([
			'2026-01-21',
			'2026-02-19',
		])
	})

	it('uses Asia/Tehran when a datetime crosses midnight into Farvardin', () => {
		const instant = new Date('2026-03-20T20:30:00Z')
		expect(jalaliPeriodRange(instant, 'month')).toEqual(['2026-03-21', '2026-04-20'])
		expect(jalaliPeriodRange(instant, 'year')).toEqual(['2026-03-21', '2027-03-20'])
	})

	it('covers the current Jalali quarter and leaves fiscal spans site-defined', () => {
		expect(resolvePersianSpan('current quarter', '2026-03-20')).toEqual([
			'2025-12-22',
			'2026-03-20',
		])
		expect(resolvePersianSpan('fiscal year to date', '2026-03-20')).toBeUndefined()
	})

	it('resolves offset quarters and years without hand-rolled Jalali month rollover', () => {
		expect(jalaliPeriodRange('2026-03-20', 'quarter', -1)).toEqual([
			'2025-09-23',
			'2025-12-21',
		])
		expect(jalaliPeriodRange('2026-03-20', 'year', -1)).toEqual([
			'2024-03-20',
			'2025-03-20',
		])
	})

	it('sends Jalali periods as Gregorian bounds while preserving English span values', () => {
		expect(calendarSpanFilter('current month', 'fa-IR', '2026-03-20')).toEqual({
			operator: 'between',
			value: ['2026-02-20', '2026-03-20'],
		})
		expect(calendarSpanFilter('current month', 'fa_IR', '2026-03-20')).toEqual({
			operator: 'between',
			value: ['2026-02-20', '2026-03-20'],
		})
		expect(calendarSpanFilter('current month', 'en-US', '2026-03-20')).toEqual({
			operator: 'within',
			value: { span: 'current month' },
		})
	})
})
