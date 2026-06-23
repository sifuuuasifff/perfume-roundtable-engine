import { useState, FormEvent } from 'react'

export interface BriefFormProps {
  onSubmit: (brief: Record<string, string>) => void
  loading: boolean
}

const initialForm = {
  target_gender: 'Unisex',
  target_market: 'Saudi Arabia',
  age_range: '25-40',
  lifestyle: 'Urban professional, social, values luxury and tradition',
  personality: 'Confident, modern, rooted in heritage, status-aware',
  occasion: 'Evening gatherings, special occasions, daily signature scent',
  character: 'Oriental woody with modern amber and musk',
  longevity: 'Long-lasting',
  projection: 'Strong',
  sillage: 'Noticeable',
  emotional_feeling: 'Luxury, confidence, modern Saudi identity, warmth',
  top_notes: 'Saffron, bergamot, pink pepper, cardamom',
  heart_notes: 'Oud, rose, amber, incense, nutmeg',
  base_notes: 'Sandalwood, musk, vanilla, leather, patchouli',
  disliked_notes: 'Overly sweet gourmand, aquatic notes, heavy floral',
  inspiration_perfumes: 'Tom Ford Oud Wood (smoothness), Amouage Interlude (complexity), MFK Baccarat Rouge 540 (modern amber projection)',
  innovation_angle: 'Modern transparent oud accord with solar amber and biotech musk for skin-adaptive longevity',
  price_positioning: 'Premium',
  bottle_direction: 'Modern Saudi — black and gold luxury with minimalist Arabic calligraphy'
}

export default function BriefForm({ onSubmit, loading }: BriefFormProps) {
  const [form, setForm] = useState(initialForm)

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    setForm(prev => ({ ...prev, [e.target.name]: e.target.value }))
  }

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    onSubmit(form)
  }

  return (
    <form onSubmit={handleSubmit}>
      <div className="form-section">
        <h2 className="form-section-title">Market & Audience</h2>
        <div className="form-grid">
          <div className="form-group">
            <label>Target Gender</label>
            <select name="target_gender" value={form.target_gender} onChange={handleChange}>
              <option>Masculine</option>
              <option>Feminine</option>
              <option>Unisex</option>
            </select>
          </div>
          <div className="form-group">
            <label>Target Market</label>
            <select name="target_market" value={form.target_market} onChange={handleChange}>
              <option>Saudi Arabia</option>
              <option>GCC</option>
              <option>Global</option>
              <option>Other</option>
            </select>
          </div>
          <div className="form-group">
            <label>Age Range</label>
            <input name="age_range" value={form.age_range} onChange={handleChange} />
          </div>
          <div className="form-group">
            <label>Price Positioning</label>
            <select name="price_positioning" value={form.price_positioning} onChange={handleChange}>
              <option>Affordable</option>
              <option>Mid-range</option>
              <option>Premium</option>
              <option>Luxury</option>
              <option>Niche luxury</option>
            </select>
          </div>
          <div className="form-group span-2">
            <label>Lifestyle</label>
            <textarea name="lifestyle" value={form.lifestyle} onChange={handleChange} />
          </div>
          <div className="form-group span-2">
            <label>Personality</label>
            <textarea name="personality" value={form.personality} onChange={handleChange} />
          </div>
          <div className="form-group span-2">
            <label>Occasion of Use</label>
            <textarea name="occasion" value={form.occasion} onChange={handleChange} />
          </div>
        </div>
      </div>

      <div className="form-section">
        <h2 className="form-section-title">Scent Character</h2>
        <div className="form-grid">
          <div className="form-group span-2">
            <label>Desired Perfume Character</label>
            <textarea name="character" value={form.character} onChange={handleChange} />
          </div>
          <div className="form-group">
            <label>Longevity</label>
            <select name="longevity" value={form.longevity} onChange={handleChange}>
              <option>Moderate</option>
              <option>Long-lasting</option>
              <option>Beast mode</option>
            </select>
          </div>
          <div className="form-group">
            <label>Projection</label>
            <select name="projection" value={form.projection} onChange={handleChange}>
              <option>Intimate</option>
              <option>Moderate</option>
              <option>Strong</option>
            </select>
          </div>
          <div className="form-group">
            <label>Sillage</label>
            <select name="sillage" value={form.sillage} onChange={handleChange}>
              <option>Soft</option>
              <option>Noticeable</option>
              <option>Room-filling</option>
            </select>
          </div>
          <div className="form-group span-2">
            <label>Emotional Feeling</label>
            <textarea name="emotional_feeling" value={form.emotional_feeling} onChange={handleChange} />
          </div>
        </div>
      </div>

      <div className="form-section">
        <h2 className="form-section-title">Notes</h2>
        <div className="form-grid">
          <div className="form-group span-2">
            <label>Top Notes</label>
            <textarea name="top_notes" value={form.top_notes} onChange={handleChange} />
          </div>
          <div className="form-group span-2">
            <label>Heart Notes</label>
            <textarea name="heart_notes" value={form.heart_notes} onChange={handleChange} />
          </div>
          <div className="form-group span-2">
            <label>Base Notes</label>
            <textarea name="base_notes" value={form.base_notes} onChange={handleChange} />
          </div>
          <div className="form-group span-2">
            <label>Notes to Dislike / Avoid</label>
            <textarea name="disliked_notes" value={form.disliked_notes} onChange={handleChange} />
          </div>
        </div>
      </div>

      <div className="form-section">
        <h2 className="form-section-title">Inspiration & Innovation</h2>
        <div className="form-grid">
          <div className="form-group span-2">
            <label>Inspiration Perfumes</label>
            <textarea name="inspiration_perfumes" value={form.inspiration_perfumes} onChange={handleChange} />
          </div>
          <div className="form-group span-2">
            <label>Innovation Angle</label>
            <textarea name="innovation_angle" value={form.innovation_angle} onChange={handleChange} />
          </div>
          <div className="form-group span-2">
            <label>Bottle & Brand Direction</label>
            <textarea name="bottle_direction" value={form.bottle_direction} onChange={handleChange} />
          </div>
        </div>
      </div>

      <button type="submit" className="submit-btn" disabled={loading}>
        {loading ? 'Running Expert Roundtable...' : 'Generate Roundtable Report'}
      </button>

      {loading && (
        <div className="loading-overlay">
          <div className="spinner" />
          <p>The expert panel is deliberating. This may take 30–60 seconds.</p>
        </div>
      )}
    </form>
  )
}
