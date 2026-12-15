import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { Check, ShieldAlert } from 'lucide-react';
import { PublicLayout } from '../../components/Layout';
import { PaymentModal } from '../../components/PaymentModal';
import { RatingWidget } from '../../components/RatingWidget';
import { formatCurrency } from '../../components/Charts';
import { useAuth } from '../../context/AuthContext';
import api, { extractApiError } from '../../services/api';

export default function PolicyDetailsPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [purchasedPolicy, setPurchasedPolicy] = useState(null);
  const [showPayModal, setShowPayModal] = useState(false);

  const [form, setForm] = useState({
    coverage_amount: '',
    duration_years: 1,
    coverage_tier: 'STANDARD',
    holder_full_name: '',
    relationship: 'SELF',
    nominee_name: '',
    nominee_relationship: '',
    vehicle_registration: '',
    vehicle_type: 'CAR',
    property_address: '',
    property_value: '',
    smoker: false,
    pre_existing_conditions: false,
  });

  useEffect(() => {
    setLoading(true);
    api
      .get(`/insurance/products/${id}/`)
      .then((res) => {
        setProduct(res.data);
        setForm((prev) => ({
          ...prev,
          coverage_amount: res.data.min_coverage_amount,
          duration_years: res.data.min_duration_years || 1,
        }));
      })
      .catch(() => setError('Insurance product not found.'))
      .finally(() => setLoading(false));
  }, [id]);

  const handlePurchase = async (e) => {
    e.preventDefault();
    if (!user) {
      navigate('/login');
      return;
    }
    setSubmitting(true);
    setError('');
    try {
      const payload = {
        product_id: Number(id),
        coverage_amount: form.coverage_amount,
        duration_years: Number(form.duration_years),
        coverage_tier: form.coverage_tier,
        holder_full_name: form.holder_full_name,
        relationship: form.relationship,
        nominee_name: form.nominee_name,
        nominee_relationship: form.nominee_relationship,
        vehicle_registration: form.vehicle_registration,
        vehicle_type: form.vehicle_type,
        property_address: form.property_address,
        property_value: form.property_value || null,
        declared_risk_factors: {
          smoker: form.smoker,
          pre_existing_conditions: form.pre_existing_conditions,
        },
      };
      const res = await api.post('/policies/purchase/', payload);
      setPurchasedPolicy(res.data);
      setShowPayModal(true);
    } catch (err) {
      setError(extractApiError(err, 'Failed to purchase policy.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PublicLayout>
      <div className="container" style={{ padding: '36px 20px' }}>
        {loading ? (
          <div className="card">Loading policy details...</div>
        ) : !product ? (
          <div className="alert alert-error">{error || 'Product not found.'}</div>
        ) : (
          <div className="grid-2" style={{ alignItems: 'start' }}>
            <div className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
                <span className="badge badge-teal">{product.category_code}</span>
                <span style={{ color: 'var(--slate-600)', fontSize: '0.85rem' }}>{product.product_code}</span>
              </div>
              <h1 style={{ margin: '0 0 8px', color: 'var(--navy-900)' }}>{product.name}</h1>
              <p style={{ color: 'var(--slate-600)' }}>{product.summary}</p>

              <div className="grid-2" style={{ background: 'var(--slate-50)', padding: 14, borderRadius: 10, margin: '16px 0' }}>
                <div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--slate-600)' }}>Coverage Range</div>
                  <strong>{formatCurrency(product.min_coverage_amount)} – {formatCurrency(product.max_coverage_amount)}</strong>
                </div>
                <div>
                  <div style={{ fontSize: '0.78rem', color: 'var(--slate-600)' }}>Duration &amp; Base Rate</div>
                  <strong>{product.min_duration_years}–{product.max_duration_years} yrs · {product.base_rate_percent}%</strong>
                </div>
              </div>

              <h3 style={{ color: 'var(--navy-900)' }}>What Is Covered</h3>
              <ul style={{ paddingLeft: 18, color: 'var(--slate-700)', display: 'grid', gap: 6 }}>
                {(product.coverage_details || []).map((item, idx) => (
                  <li key={idx}><Check size={14} color="var(--success)" style={{ marginRight: 6 }} />{item}</li>
                ))}
              </ul>

              <h3 style={{ color: 'var(--navy-900)', marginTop: 18 }}>Exclusions</h3>
              <ul style={{ paddingLeft: 18, color: 'var(--slate-600)', display: 'grid', gap: 6 }}>
                {(product.exclusions || []).map((item, idx) => (
                  <li key={idx}><ShieldAlert size={14} color="var(--warning)" style={{ marginRight: 6 }} />{item}</li>
                ))}
              </ul>

              <div style={{ marginTop: 18, background: 'var(--slate-50)', padding: 12, borderRadius: 8 }}>
                <strong>Eligibility:</strong> {product.eligibility_summary}
              </div>
              {product.claim_requirements_summary && (
                <div style={{ marginTop: 10, background: 'var(--slate-50)', padding: 12, borderRadius: 8 }}>
                  <strong>Claim Documentation Requirements:</strong> {product.claim_requirements_summary}
                </div>
              )}
            </div>

            <div className="card">
              <h2 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Configure &amp; Purchase Policy</h2>
              <p style={{ margin: '0 0 12px', fontSize: '0.84rem', color: 'var(--slate-600)' }}>
                Illustrative local quote engine · Instant simulated checkout without real card charges.
              </p>
              {error && <div className="alert alert-error">{error}</div>}

              {purchasedPolicy ? (
                <div>
                  <div className="alert alert-success">
                    Policy <strong>{purchasedPolicy.policy_number}</strong> created (Status: {purchasedPolicy.status}).
                    Illustrative Premium: <strong>{formatCurrency(purchasedPolicy.premium_amount)}</strong>.
                  </div>
                  {purchasedPolicy.advisory_risk_assessment && (
                    <div className="alert alert-info">
                      <strong>Advisory Local AI Risk Score:</strong> {purchasedPolicy.advisory_risk_assessment.risk_score}/100 ({purchasedPolicy.advisory_risk_assessment.risk_category})
                    </div>
                  )}
                  <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                    {purchasedPolicy.status === 'PENDING_PAYMENT' && (
                      <button type="button" className="btn btn-teal" onClick={() => setShowPayModal(true)}>
                        Pay Simulated Premium Now
                      </button>
                    )}
                    <Link to="/my-policies" className="btn btn-primary">
                      Go to My Policies
                    </Link>
                  </div>
                </div>
              ) : user?.role === 'ADMIN' ? (
                <div className="alert alert-info">
                  Administrator accounts manage products and review policies. Switch to a Customer account to purchase policies.
                </div>
              ) : (
                <form onSubmit={handlePurchase}>
                  <div className="grid-2">
                    <div className="form-group">
                      <label className="form-label" htmlFor="pur-cov">Coverage Amount (₹)</label>
                      <input
                        id="pur-cov"
                        type="number"
                        className="form-control"
                        min={product.min_coverage_amount}
                        max={product.max_coverage_amount}
                        required
                        value={form.coverage_amount}
                        onChange={(e) => setForm({ ...form, coverage_amount: e.target.value })}
                      />
                    </div>
                    <div className="form-group">
                      <label className="form-label" htmlFor="pur-dur">Duration (Years)</label>
                      <input
                        id="pur-dur"
                        type="number"
                        className="form-control"
                        min={product.min_duration_years}
                        max={product.max_duration_years}
                        required
                        value={form.duration_years}
                        onChange={(e) => setForm({ ...form, duration_years: e.target.value })}
                      />
                    </div>
                  </div>

                  <div className="grid-2">
                    <div className="form-group">
                      <label className="form-label" htmlFor="pur-tier">Coverage Tier</label>
                      <select
                        id="pur-tier"
                        className="form-control"
                        value={form.coverage_tier}
                        onChange={(e) => setForm({ ...form, coverage_tier: e.target.value })}
                      >
                        <option value="BASIC">Basic</option>
                        <option value="STANDARD">Standard</option>
                        <option value="COMPREHENSIVE">Comprehensive</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label className="form-label" htmlFor="pur-holder">Insured Holder Name</label>
                      <input
                        id="pur-holder"
                        type="text"
                        className="form-control"
                        placeholder="Defaults to your profile name"
                        value={form.holder_full_name}
                        onChange={(e) => setForm({ ...form, holder_full_name: e.target.value })}
                      />
                    </div>
                  </div>

                  {(product.category_code === 'LIFE' || product.category_code === 'HEALTH') && (
                    <div className="grid-2">
                      <div className="form-group">
                        <label className="form-label" htmlFor="pur-nom">
                          Nominee Name {product.category_code === 'LIFE' ? '*' : '(Optional)'}
                        </label>
                        <input
                          id="pur-nom"
                          type="text"
                          className="form-control"
                          required={product.category_code === 'LIFE'}
                          value={form.nominee_name}
                          onChange={(e) => setForm({ ...form, nominee_name: e.target.value })}
                        />
                      </div>
                      <div className="form-group">
                        <label className="form-label" htmlFor="pur-nom-rel">
                          Nominee Relationship {product.category_code === 'LIFE' ? '*' : ''}
                        </label>
                        <input
                          id="pur-nom-rel"
                          type="text"
                          className="form-control"
                          required={product.category_code === 'LIFE'}
                          placeholder="e.g. Spouse, Parent, Child"
                          value={form.nominee_relationship}
                          onChange={(e) => setForm({ ...form, nominee_relationship: e.target.value })}
                        />
                      </div>
                    </div>
                  )}

                  {product.category_code === 'VEHICLE' && (
                    <div className="grid-2">
                      <div className="form-group">
                        <label className="form-label" htmlFor="pur-vreg">Vehicle Registration *</label>
                        <input
                          id="pur-vreg"
                          type="text"
                          className="form-control"
                          required
                          placeholder="e.g. KA-01-AB-1234"
                          value={form.vehicle_registration}
                          onChange={(e) => setForm({ ...form, vehicle_registration: e.target.value })}
                        />
                      </div>
                      <div className="form-group">
                        <label className="form-label" htmlFor="pur-vtype">Vehicle Type *</label>
                        <select
                          id="pur-vtype"
                          className="form-control"
                          value={form.vehicle_type}
                          onChange={(e) => setForm({ ...form, vehicle_type: e.target.value })}
                        >
                          <option value="CAR">Car</option>
                          <option value="TWO_WHEELER">Two-Wheeler</option>
                          <option value="COMMERCIAL">Commercial</option>
                        </select>
                      </div>
                    </div>
                  )}

                  {product.category_code === 'PROPERTY' && (
                    <div className="grid-2">
                      <div className="form-group">
                        <label className="form-label" htmlFor="pur-paddr">Property Address *</label>
                        <input
                          id="pur-paddr"
                          type="text"
                          className="form-control"
                          required
                          value={form.property_address}
                          onChange={(e) => setForm({ ...form, property_address: e.target.value })}
                        />
                      </div>
                      <div className="form-group">
                        <label className="form-label" htmlFor="pur-pval">Declared Property Value (₹) *</label>
                        <input
                          id="pur-pval"
                          type="number"
                          className="form-control"
                          required
                          min="10000"
                          value={form.property_value}
                          onChange={(e) => setForm({ ...form, property_value: e.target.value })}
                        />
                      </div>
                    </div>
                  )}

                  <div style={{ display: 'flex', gap: 16, marginBottom: 16, flexWrap: 'wrap' }}>
                    <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.88rem' }}>
                      <input
                        type="checkbox"
                        checked={form.smoker}
                        onChange={(e) => setForm({ ...form, smoker: e.target.checked })}
                      />
                      Tobacco / Smoker
                    </label>
                    <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.88rem' }}>
                      <input
                        type="checkbox"
                        checked={form.pre_existing_conditions}
                        onChange={(e) => setForm({ ...form, pre_existing_conditions: e.target.checked })}
                      />
                      Pre-existing medical condition
                    </label>
                  </div>

                  <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                    <button type="submit" className="btn btn-teal" disabled={submitting}>
                      {submitting ? 'Creating Policy...' : user ? 'Purchase Policy' : 'Login to Purchase'}
                    </button>
                    <Link to={`/calculator?category=${product.category_code}&product=${product.id}`} className="btn btn-outline">
                      Estimate Premium First
                    </Link>
                  </div>
                </form>
              )}
            </div>
          </div>
        )}

        {product && (
          <div style={{ marginTop: 24 }}>
            <RatingWidget reviewableType="PRODUCT" reviewableId={Number(id)} allowSubmit={Boolean(user)} />
          </div>
        )}

        {showPayModal && purchasedPolicy && (
          <PaymentModal
            policy={purchasedPolicy}
            onClose={() => setShowPayModal(false)}
            onCompleted={(tx) => {
              if (tx.status === 'SUCCESS') {
                setPurchasedPolicy((prev) => ({ ...prev, status: 'ACTIVE' }));
              }
            }}
          />
        )}
      </div>
    </PublicLayout>
  );
}
