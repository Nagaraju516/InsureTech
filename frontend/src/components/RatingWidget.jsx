import React, { useEffect, useState } from 'react';
import { Star } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import api, { extractApiError } from '../services/api';

export function RatingWidget({ reviewableType = 'PLATFORM', reviewableId = 0, allowSubmit = true }) {
  const { user } = useAuth();
  const [summary, setSummary] = useState(null);
  const [rating, setRating] = useState(9);
  const [feedback, setFeedback] = useState('');
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const loadRatings = () => {
    setLoading(true);
    api
      .get(`/analytics/ratings/?reviewable_type=${reviewableType}&reviewable_id=${reviewableId}`)
      .then((res) => setSummary(res.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadRatings();
  }, [reviewableType, reviewableId]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    setSuccess('');
    try {
      await api.post('/analytics/ratings/', {
        reviewable_type: reviewableType,
        reviewable_id: reviewableId,
        rating: Number(rating),
        feedback,
      });
      setSuccess('Thank you! Your genuine 1–10 rating and feedback have been recorded.');
      setFeedback('');
      loadRatings();
    } catch (err) {
      setError(extractApiError(err, 'Could not submit feedback.'));
    } finally {
      setSubmitting(false);
    }
  };

  const maxBucket = Math.max(1, ...(summary?.distribution || []).map((b) => b.count));

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
        <div>
          <h3 style={{ margin: 0, color: 'var(--navy-900)', display: 'flex', alignItems: 'center', gap: 8 }}>
            <Star size={20} color="var(--teal-600)" />
            Genuine Platform Ratings &amp; Feedback (1–10 Scale)
          </h3>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)', fontSize: '0.88rem' }}>
            Real verified user reviews only — zero fabricated scores or invented testimonials.
          </p>
        </div>
        <div style={{ textAlign: 'right' }}>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--navy-900)' }}>
            {summary?.average_rating != null ? `${summary.average_rating} / 10` : 'No ratings yet'}
          </div>
          <div style={{ fontSize: '0.82rem', color: 'var(--slate-600)' }}>
            {summary?.total_reviews || 0} verified review(s)
          </div>
        </div>
      </div>

      {!loading && summary && (
        <div className="grid-2" style={{ marginTop: 18 }}>
          <div>
            <strong style={{ fontSize: '0.86rem', color: 'var(--slate-700)' }}>Score Distribution (1–10)</strong>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6, marginTop: 8 }}>
              {[...summary.distribution].reverse().map((bucket) => (
                <div key={bucket.score} style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '0.8rem' }}>
                  <span style={{ width: 28, fontWeight: 700 }}>{bucket.score}/10</span>
                  <div style={{ flex: 1, height: 8, background: 'var(--slate-100)', borderRadius: 999 }}>
                    <div
                      style={{
                        width: `${Math.round((bucket.count / maxBucket) * 100)}%`,
                        height: '100%',
                        background: 'var(--teal-600)',
                        borderRadius: 999,
                      }}
                    />
                  </div>
                  <span style={{ width: 22, textAlign: 'right', color: 'var(--slate-600)' }}>{bucket.count}</span>
                </div>
              ))}
            </div>
          </div>

          <div>
            {allowSubmit && user && !summary.my_submitted ? (
              <form onSubmit={handleSubmit}>
                <strong style={{ fontSize: '0.86rem', color: 'var(--slate-700)' }}>Rate Your Experience</strong>
                {error && <div className="alert alert-error" style={{ marginTop: 8 }}>{error}</div>}
                {success && <div className="alert alert-success" style={{ marginTop: 8 }}>{success}</div>}
                <div className="form-group" style={{ marginTop: 10 }}>
                  <label className="form-label" htmlFor="rating-score">
                    Score (1 = Poor, 10 = Excellent): <strong>{rating}/10</strong>
                  </label>
                  <input
                    id="rating-score"
                    type="range"
                    min="1"
                    max="10"
                    value={rating}
                    onChange={(e) => setRating(e.target.value)}
                    style={{ width: '100%' }}
                  />
                </div>
                <div className="form-group">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <label className="form-label" htmlFor="rating-feedback">
                      Written Feedback
                    </label>
                    <span style={{ fontSize: '0.76rem', color: 'var(--slate-600)' }}>
                      {feedback.length}/500 chars
                    </span>
                  </div>
                  <textarea
                    id="rating-feedback"
                    className="form-control"
                    rows={3}
                    required
                    minLength={5}
                    maxLength={500}
                    placeholder="Share honest feedback about usability, clarity, or claim tracking..."
                    value={feedback}
                    onChange={(e) => setFeedback(e.target.value)}
                  />
                </div>
                <button type="submit" className="btn btn-primary btn-sm" disabled={submitting}>
                  {submitting ? 'Submitting...' : 'Submit Rating'}
                </button>
              </form>
            ) : (
              <div>
                <strong style={{ fontSize: '0.86rem', color: 'var(--slate-700)' }}>Recent Verified Feedback</strong>
                {summary.my_submitted && (
                  <div className="alert alert-info" style={{ marginTop: 8 }}>
                    You have already submitted feedback for this item (duplicate ratings prevented).
                  </div>
                )}
                {summary.reviews.length === 0 ? (
                  <p style={{ color: 'var(--slate-600)', fontSize: '0.88rem', marginTop: 8 }}>
                    No customer feedback submitted yet. Be the first authenticated user to rate your experience.
                  </p>
                ) : (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginTop: 8 }}>
                    {summary.reviews.slice(0, 4).map((rev) => (
                      <div key={rev.id} style={{ padding: 10, background: 'var(--slate-50)', borderRadius: 8 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.84rem' }}>
                          <strong>{rev.user_full_name}</strong>
                          <span className="badge badge-teal">{rev.rating}/10</span>
                        </div>
                        <p style={{ margin: '4px 0 0', fontSize: '0.85rem', color: 'var(--slate-700)' }}>{rev.feedback}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default RatingWidget;
