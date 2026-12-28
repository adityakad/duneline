import { useEffect, useRef, useState } from 'react'

/** Opens the share menu on phones and tablets. Elsewhere, copies the link. */
export function Share({ url, text, children }: { url: string; text: string; children: string }) {
  const [last, set] = useState<{ url: string; how: 'copied' | 'manual' } | null>(null)
  // once the choices change, the earlier link is out of date
  const state = last?.url === url ? last.how : 'idle'
  const field = useRef<HTMLInputElement>(null)
  useEffect(() => {
    if (state === 'manual') field.current?.select()
    if (state !== 'copied') return
    const id = setTimeout(() => set(null), 4000)
    return () => clearTimeout(id)
  }, [state])

  const share = async () => {
    if ('share' in navigator && matchMedia('(pointer: coarse)').matches) {
      try { return await navigator.share({ title: 'Duneline', text, url }) }
      catch (e) { if ((e as Error).name === 'AbortError') return } // they closed the menu
    }
    try { await navigator.clipboard.writeText(url); set({ url, how: 'copied' }) }
    catch { set({ url, how: 'manual' }) }
  }

  return (
    <div className="share">
      <button type="button" onClick={share} data-copied={state === 'copied' || undefined}>
        <svg viewBox="0 0 24 24" aria-hidden="true">
          {state === 'copied' ? <path d="m5 12.5 4.5 4.5L19 7.5" /> : <path d="M12 15V4M8 7.5 12 3.5l4 4M6 11H5v9h14v-9h-1" />}
        </svg>
        {state === 'copied' ? 'Link copied' : children}
      </button>
      <span role="status" className="sr">{state === 'copied' ? 'Link copied' : ''}</span>
      {state === 'manual' && (
        <label>Copy this link<input ref={field} readOnly value={url} onFocus={(e) => e.target.select()} /></label>
      )}
    </div>
  )
}
