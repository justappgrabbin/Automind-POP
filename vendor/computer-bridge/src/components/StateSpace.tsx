import { useCallback, useEffect, useMemo, useState } from 'react'
import { ArrowRight, Binary, Braces, Compass, Dices, GitBranch, LocateFixed, Orbit, ScanLine } from 'lucide-react'
import { useComputer, errorText } from '@/context/ComputerContext'
import { BusyButton, CopyButton, EmptyState, InlineError } from './Common'
import type { AddressingSchema, SemanticAddress } from '@/types'

type ReadingDimension = SemanticAddress['reading_dimension']
type FieldValue = string | number

type Subdivision = {
  gate_interval: string
  gate_interval_arcseconds: string
  offset_arcseconds: string
  line: number
  color: number
  tone: number
  base: number
  line_offset_arcseconds: string
  color_offset_arcseconds: string
  tone_offset_arcseconds: string
  base_offset_arcseconds: string
  note: string
}

const DEFAULT_FIELDS: Record<string, FieldValue> = {
  planet: 'sun', dimension: 'movement', zodiac: 'aries', gate: 1, line: 1,
  color: 1, tone: 1, base: 1, degree: 0, minute: 0, second: 0, arcsecond: 0, house: 1,
}

const DIMENSION_LABELS: Record<ReadingDimension, string> = {
  movement: 'Movement / Where', evolution: 'Evolution / What', being: 'Being / When',
  design: 'Design / Why', space: 'Space / Who',
}

export default function StateSpace() {
  const { api } = useComputer()
  const [schema, setSchema] = useState<AddressingSchema | null>(null)
  const [result, setResult] = useState<SemanticAddress | null>(null)
  const [seed, setSeed] = useState('AutoMind / Personal Computer / r1.1')
  const [address, setAddress] = useState('')
  const [fields, setFields] = useState<Record<string, FieldValue>>(DEFAULT_FIELDS)
  const [readingDimension, setReadingDimension] = useState<ReadingDimension>('movement')
  const [sectionCount, setSectionCount] = useState(4)
  const [binaryState, setBinaryState] = useState(0)
  const [changingLines, setChangingLines] = useState<number[]>([1])
  const [transitionField, setTransitionField] = useState('gate')
  const [transitionValue, setTransitionValue] = useState('2')
  const [offset, setOffset] = useState('0')
  const [subdivision, setSubdivision] = useState<Subdivision | null>(null)
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    if (!api) return
    api.get<AddressingSchema>('/api/v1/addressing/schema').then(setSchema).catch((reason) => setError(errorText(reason)))
  }, [api])

  const accept = useCallback((next: SemanticAddress) => {
    setResult(next)
    setAddress(next.address)
    setFields(next.fields)
    setReadingDimension(next.reading_dimension)
    setSectionCount(next.section_count)
    if (next.binary_state !== undefined) setBinaryState(next.binary_state)
    if (next.binary_after !== undefined) setBinaryState(next.binary_after)
    setError('')
  }, [])

  const run = useCallback(async (key: string, operation: () => Promise<SemanticAddress>) => {
    setBusy(key)
    setError('')
    try { accept(await operation()) } catch (reason) { setError(errorText(reason)) } finally { setBusy('') }
  }, [accept])

  const generate = () => run('generate', () => api!.post('/api/v1/addressing/from-seed', { seed, reading_dimension: readingDimension, section_count: sectionCount }))
  const read = () => run('read', () => api!.post('/api/v1/addressing/read', { address, reading_dimension: readingDimension, section_count: sectionCount }))
  const encode = () => run('encode', () => api!.post('/api/v1/addressing/encode', { fields, reading_dimension: readingDimension, section_count: sectionCount }))

  const currentAddress = result?.address
  useEffect(() => {
    if (!api || !currentAddress) return
    const timer = window.setTimeout(() => {
      api.post<SemanticAddress>('/api/v1/addressing/read', { address: currentAddress, reading_dimension: readingDimension, section_count: sectionCount })
        .then((next) => { setResult((current) => current ? { ...current, ...next } : next); setError('') })
        .catch((reason) => setError(errorText(reason)))
    }, 120)
    return () => window.clearTimeout(timer)
  }, [api, readingDimension, sectionCount, currentAddress])

  const transition = () => run('transition', () => api!.post('/api/v1/addressing/transition', {
    address, binary_state: binaryState, changes: { [transitionField]: transitionValue }, changing_lines: changingLines,
    reading_dimension: readingDimension, section_count: sectionCount,
  }))

  const subdivide = async () => {
    if (!api) return
    setBusy('subdivide')
    setError('')
    try { setSubdivision(await api.post<Subdivision>('/api/v1/addressing/subdivide', { offset_arcseconds: offset })) }
    catch (reason) { setError(errorText(reason)) }
    finally { setBusy('') }
  }

  const applySubdivision = () => {
    if (!subdivision) return
    setFields((current) => ({ ...current, line: subdivision.line, color: subdivision.color, tone: subdivision.tone, base: subdivision.base }))
    setResult(null)
  }

  const fieldControl = (name: string) => {
    const value = fields[name] ?? ''
    const update = (next: string) => { setFields((current) => ({ ...current, [name]: next })); setResult(null) }
    if (name === 'planet' || name === 'zodiac' || name === 'dimension') {
      const options = name === 'planet' ? schema?.planets : name === 'zodiac' ? schema?.zodiac : schema?.dimensions
      return <select value={String(value)} onChange={(event) => update(event.target.value)}>{(options || [String(value)]).map((option) => <option key={option} value={option}>{option}</option>)}</select>
    }
    const range = schema?.ranges[name]
    return <input type="number" value={String(value)} min={range?.minimum} max={range?.maximum} onChange={(event) => update(event.target.value)} />
  }

  const sectionGroups = useMemo(() => schema?.sections || [
    { name: 'place', fields: ['planet', 'dimension', 'zodiac'] },
    { name: 'opcode', fields: ['gate', 'line', 'color', 'tone', 'base'] },
    { name: 'arc', fields: ['degree', 'minute', 'second', 'arcsecond'] },
    { name: 'relation', fields: ['house'] },
  ], [schema])

  return (
    <div className="state-space">
      <section className="panel state-space-intro">
        <div className="section-heading"><div><span className="section-index">APC1 / THIRTEEN FIELDS RETAINED</span><h2>Address the path, not a flattened label.</h2></div><Orbit size={20} /></div>
        <p>Generate a deterministic synthetic address, read all thirteen fields through one to four structural sections, edit the complete coordinate, subdivide a gate exactly, or derive the next place with explicit XOR transitions.</p>
        <div className="address-invariants"><span>13 stored fields</span><span>5 reading dimensions</span><span>4 structural sections</span><span>Space is derived</span><span>How is transitional</span></div>
      </section>
      <InlineError message={error} />

      <div className="state-space-layout">
        <div className="state-space-controls">
          <section className="panel address-operation">
            <div className="operation-heading"><Dices size={17} /><div><h3>Deterministic seed</h3><p>Repeatable SHA-256 entity address; never an astronomical birth or transit calculation.</p></div></div>
            <label className="field-label">Seed<input value={seed} onChange={(event) => setSeed(event.target.value)} /></label>
            <BusyButton busy={busy === 'generate'} className="button primary wide" onClick={generate} disabled={!seed.trim()}>Generate synthetic address</BusyButton>
          </section>

          <section className="panel address-operation">
            <div className="operation-heading"><ScanLine size={17} /><div><h3>Read an existing address</h3><p>Parsing requires the prefix and every one of the thirteen fields.</p></div></div>
            <label className="field-label">Complete apc1 address<textarea rows={3} value={address} onChange={(event) => setAddress(event.target.value)} placeholder="apc1:sun:movement:aries:1:1:1:1:1:0:0:0:0:1" /></label>
            <BusyButton busy={busy === 'read'} className="button secondary wide" onClick={read} disabled={!address.trim()}>Read complete address</BusyButton>
          </section>

          <section className="panel address-operation reading-operation">
            <div className="operation-heading"><Compass size={17} /><div><h3>Reading view</h3><p>Presentation order changes; no stored coordinate is removed.</p></div></div>
            <label className="field-label">Reading dimension<select value={readingDimension} onChange={(event) => setReadingDimension(event.target.value as ReadingDimension)}>{(schema?.dimensions || Object.keys(DIMENSION_LABELS)).map((dimension) => <option key={dimension} value={dimension}>{DIMENSION_LABELS[dimension as ReadingDimension]}</option>)}</select></label>
            <div className="section-count" role="group" aria-label="Visible structural sections">{[1, 2, 3, 4].map((count) => <button key={count} className={sectionCount === count ? 'active' : ''} aria-pressed={sectionCount === count} onClick={() => setSectionCount(count)}>{count} {count === 1 ? 'section' : 'sections'}</button>)}</div>
          </section>
        </div>

        <section className="panel address-reader">
          {result ? <>
            <div className="address-canonical"><div><span className="section-index">{result.origin || 'COMPLETE ADDRESS'} / {result.retained_field_count} OF 13 FIELDS</span><code>{result.address}</code></div><CopyButton value={result.address} label="Copy address" /></div>
            {result.note && <p className="security-note">{result.note}</p>}
            <div className="address-sections">
              {result.sections.map((section, index) => <section key={section.name}><header><span>0{index + 1}</span><h3>{section.name}</h3></header><div>{section.fields.map((field) => <dl key={field.name}><dt>{field.name}</dt><dd>{String(field.value)}</dd></dl>)}</div></section>)}
            </div>
            <div className="reading-path"><span>FULL READING ORDER</span><div>{result.reading_order.map((name, index) => <span key={name}>{index > 0 && <ArrowRight size={12} />}<code>{name}</code></span>)}</div></div>
            <div className="five-ws-grid">{Object.entries(result.five_ws).map(([interrogative, item]) => <div key={interrogative}><strong>{interrogative}</strong><span>{item.dimension}</span><small>{item.role}</small></div>)}</div>
            <div className="derived-space"><Orbit size={16} /><p><strong>Space / Who is derived.</strong> {result.space.rule}</p></div>
            {(result.how || result.differences) && <div className="transition-result"><span className="section-index">DERIVED HOW / NEXT PLACE</span><p>{result.how}</p><div className="binary-transition"><code>{result.binary_bits ?? result.binary_bits_before}</code><Binary size={16} /><code>{result.binary_bits_after}</code><strong>{result.binary_state ?? result.binary_before} XOR line mask → {result.binary_after}</strong></div><div className="difference-list">{result.differences?.map((difference) => <code key={difference.field}>{difference.field}: {String(difference.from)} → {String(difference.to)}</code>)}</div></div>}
          </> : <EmptyState title="No address loaded" detail="Generate from a seed or read a complete apc1 address. The editor below also retains all thirteen fields when no reading view is open." />}
        </section>
      </div>

      <section className="panel address-editor-panel">
        <div className="section-heading"><div><span className="section-index">COORDINATE EDITOR</span><h2>Thirteen explicit fields.</h2></div><Braces size={19} /></div>
        <p>Edit any structural section, then encode the complete coordinate. Numeric bounds are enforced by the engine.</p>
        <div className="field-section-grid">{sectionGroups.map((section) => <fieldset key={section.name}><legend>{section.name}</legend>{section.fields.map((name) => <label className="field-label" key={name}>{name}{fieldControl(name)}</label>)}</fieldset>)}</div>
        <BusyButton busy={busy === 'encode'} className="button primary" onClick={encode}>Encode all thirteen fields</BusyButton>
      </section>

      <div className="state-space-lower-grid">
        <section className="panel transition-panel">
          <div className="operation-heading"><GitBranch size={17} /><div><h3>Explicit transition</h3><p>Change one named field and XOR selected lines. Line 1 is the bottom line and bit zero.</p></div></div>
          <div className="form-grid two">
            <label className="field-label">Field<select value={transitionField} onChange={(event) => { setTransitionField(event.target.value); setTransitionValue(String(fields[event.target.value] ?? '')) }}>{schema?.field_order.map((name) => <option key={name}>{name}</option>)}</select></label>
            <label className="field-label">Next value<input value={transitionValue} onChange={(event) => setTransitionValue(event.target.value)} /></label>
            <label className="field-label">Six-bit binary state<input type="number" min={0} max={63} value={binaryState} onChange={(event) => setBinaryState(Number(event.target.value))} /></label>
          </div>
          <div className="line-xor" role="group" aria-label="Changing lines">{[1, 2, 3, 4, 5, 6].map((line) => <button key={line} className={changingLines.includes(line) ? 'active' : ''} aria-pressed={changingLines.includes(line)} onClick={() => setChangingLines((lines) => lines.includes(line) ? lines.filter((item) => item !== line) : [...lines, line].sort())}><span>LINE {line}</span><small>bit {line - 1}</small></button>)}</div>
          <BusyButton busy={busy === 'transition'} className="button primary wide" onClick={transition} disabled={!address.trim()}>Derive How and next place</BusyButton>
        </section>

        <section className="panel subdivision-panel">
          <div className="operation-heading"><LocateFixed size={17} /><div><h3>Exact gate subdivision</h3><p>One gate is 5°37′30″ = 20,250 arcseconds: 6 lines × 6 colors × 6 tones × 5 bases.</p></div></div>
          <label className="field-label">Offset within gate, in arcseconds<input value={offset} onChange={(event) => setOffset(event.target.value)} placeholder="0 to less than 20250; fractions accepted" /></label>
          <BusyButton busy={busy === 'subdivide'} className="button secondary wide" onClick={subdivide} disabled={!offset.trim()}>Subdivide exactly</BusyButton>
          {subdivision && <div className="subdivision-result"><div>{(['line', 'color', 'tone', 'base'] as const).map((name) => <dl key={name}><dt>{name}</dt><dd>{subdivision[name]}</dd></dl>)}</div><p>Offset {subdivision.offset_arcseconds} / {subdivision.gate_interval_arcseconds} arcseconds</p><small>{subdivision.note}</small><button className="button ghost compact" onClick={applySubdivision}>Apply to coordinate editor</button></div>}
        </section>
      </div>
    </div>
  )
}
