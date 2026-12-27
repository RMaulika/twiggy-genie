
import React, {useEffect, useRef, useState} from 'react';
import {request, money, chatWithGenie} from './api';

const MCP_URL = import.meta.env.VITE_MCP_URL || 'http://127.0.0.1:8001/mcp';

const cities = ['Bengaluru', 'Mumbai', 'Delhi', 'Hyderabad', 'Chennai', 'Pune'];

const initialMessage = {
  role: 'assistant',
  text: 'Hi! I’m Genie. Tell me what you feel like eating, or browse restaurants. I can search restaurants, show menus, add dishes to your cart, and help you review an order before you confirm it.'
};

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem('twiggy_token') || '');

  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('twiggy_user') || 'null');
    } catch {
      return null;
    }
  });

  const [authMode, setAuthMode] = useState('login');

  const [auth, setAuth] = useState({
    email: '',
    password: '',
    full_name: '',
    address: '',
    city: 'Bengaluru',
    diet: 'veg',
    allergens: '',
    default_budget: 500
  });

  const [restaurants, setRestaurants] = useState([]);
  const [selected, setSelected] = useState(null);
  const [menu, setMenu] = useState([]);
  const [cart, setCart] = useState(null);

  const [messages, setMessages] = useState([initialMessage]);
  const [draft, setDraft] = useState('');
  const [busy, setBusy] = useState(false);
  const [activity, setActivity] = useState([]);
  const [error, setError] = useState('');

  const [order, setOrder] = useState(null);
  const [trackId, setTrackId] = useState('');

  const [city, setCity] = useState('Bengaluru');
  const [cuisine, setCuisine] = useState('');

  const chatEnd = useRef(null);

  const authed = !!token;

  const log = (name, detail = '') => {
    setActivity(a => [
      {
        id: Date.now() + Math.random(),
        name,
        detail,
        status: 'done'
      },
      ...a
    ].slice(0, 8));
  };

  const addMessage = (role, text, extra = {}) => {
    setMessages(m => [...m, {role, text, ...extra}]);
  };

  async function loadCart(t = token) {
    const c = await request('/api/cart', {token: t});
    setCart(c);
    return c;
  }

  async function loadRestaurants(c = city, cu = cuisine) {
    const q = new URLSearchParams({
      city: c,
      limit: '50'
    });

    if (cu.trim()) {
      q.set('cuisine', cu.trim());
    }

    const d = await request(`/api/restaurants?${q}`);
    setRestaurants(d.items || []);
    return d.items || [];
  }

  async function openRestaurant(r) {
    setSelected(r);
    setMenu([]);

    try {
      log('get_menu', r.name);

      const d = await request(`/api/restaurants/${r.id}/menu`);
      setMenu(d.dishes || []);
    } catch (e) {
      setError(e.message);
    }
  }

  useEffect(() => {
    loadRestaurants().catch(e => setError(e.message));
  }, []);

  useEffect(() => {
    if (token) {
      localStorage.setItem('twiggy_token', token);

      if (user) {
        localStorage.setItem('twiggy_user', JSON.stringify(user));
      }

      loadCart().catch(() => logout());
    }
  }, [token]);

  useEffect(() => {
    chatEnd.current?.scrollIntoView({behavior: 'smooth'});
  }, [messages, busy]);

  function logout() {
    setToken('');
    setUser(null);
    setCart(null);

    localStorage.removeItem('twiggy_token');
    localStorage.removeItem('twiggy_user');

    setOrder(null);
  }

  async function authenticate(e) {
    e.preventDefault();
    setError('');
    setBusy(true);

    try {
      const path = authMode === 'login'
        ? '/api/auth/login'
        : '/api/auth/signup';

      const payload = authMode === 'login'
        ? {
            email: auth.email,
            password: auth.password
          }
        : {
            ...auth,
            allergens: auth.allergens
              .split(',')
              .map(x => x.trim())
              .filter(Boolean),
            default_budget: Number(auth.default_budget)
          };

      const d = await request(path, {
        method: 'POST',
        body: JSON.stringify(payload)
      });

      setToken(d.access_token);
      setUser(d.user);

      addMessage(
        'assistant',
        `Welcome${d.user.full_name ? `, ${d.user.full_name}` : ''}! Your profile is ready. What should we find today?`
      );
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function addDish(dish) {
    if (!authed) {
      setError('Please sign in before adding items to your cart.');
      return;
    }

    try {
      log('add_to_cart', dish.name);

      const c = await request('/api/cart/items', {
        token,
        method: 'POST',
        body: JSON.stringify({
          dish_id: dish.id,
          quantity: 1
        })
      });

      setCart(c);
      addMessage('assistant', `${dish.name} added to your cart.`);
      setError('');
    } catch (e) {
      setError(e.message);
    }
  }

  async function showCart() {
    if (!authed) {
      addMessage('assistant', 'Sign in to view your personal cart.');
      return;
    }

    try {
      log('view_cart');

      const c = await loadCart();

      addMessage(
        'assistant',
        c.items.length
          ? `Your cart has ${c.item_count} item(s) from ${c.restaurant_name}. Subtotal: ${money(c.subtotal)}.`
          : 'Your cart is empty. Browse a restaurant to add something delicious.'
      );
    } catch (e) {
      setError(e.message);
    }
  }

  async function doPreview() {
  if (!authed) {
    addMessage('assistant', 'Please sign in before reviewing your order.');
    return;
  }

  await runPrompt('Preview my order.');
}

  async function trackOrder(id = trackId) {
    if (!id.trim()) return;

    try {
      log('track_order', id);

      const o = await request(
        `/api/orders/${encodeURIComponent(id.trim())}`,
        {token}
      );

      setOrder(o);

      addMessage(
        'assistant',
        `Order ${o.public_id} is currently ${o.status}.`
      );
    } catch (e) {
      setError(e.message);
    }
  }

  // Real Gemini-powered Genie conversation through the Agent Service.
  async function runPrompt(text) {
    const q = text.trim();

    if (!q || busy) return;

    if (!authed) {
      setDraft('');
      addMessage('user', q);

      addMessage(
        'assistant',
        'Please sign in first so I can securely access your cart, restaurants and orders.'
      );

      return;
    }

    setDraft('');
    setBusy(true);
    setError('');

    const history = [
      ...messages
        .filter(m => m.role === 'user' || m.role === 'assistant')
        .map(m => ({
          role: m.role,
          content: m.text
        })),
      {
        role: 'user',
        content: q
      }
    ].slice(-30);

    addMessage('user', q);

    try {
      const result = await chatWithGenie(history, token);

      addMessage(
        'assistant',
        result.reply || 'I could not generate a response. Please try again.'
      );

      const actions = result.actions || [];

      if (actions.length) {
        setActivity(current => [
          ...actions.map((action, index) => ({
            id: Date.now() + index + Math.random(),
            name: action.name,
            detail: action.detail || '',
            status: action.status || 'done'
          })),
          ...current
        ].slice(0, 8));

        // Refresh the cart after cart or order operations.
        if (
          actions.some(action =>
            [
              'add_to_cart',
              'view_cart',
              'clear_cart',
              'place_order',
              'cancel_order'
            ].includes(action.name)
          )
        ) {
          await loadCart().catch(() => {});
        }

        // Refresh restaurants after an AI restaurant search.
        if (
          actions.some(action =>
            action.name === 'search_restaurants'
          )
        ) {
          await loadRestaurants().catch(() => {});
        }
      }
    } catch (e) {
      setError(e.message);
      addMessage('assistant', `Something went wrong: ${e.message}`);
    } finally {
      setBusy(false);
    }
  }

  const itemCount = cart?.item_count || 0;

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">t</div>
          <div>
            <b>twiggy genie</b>
            <small>your food, your way</small>
          </div>
        </div>

        <div className="top-actions">
          <span className="api-pill">
            <i/> API {authed ? 'connected' : 'ready'}
          </span>

          {authed ? (
            <>
              <span className="user-label">
                {user?.full_name || user?.email || 'Signed in'}
              </span>
              <button className="btn ghost small" onClick={logout}>
                Sign out
              </button>
            </>
          ) : (
            <span className="user-label">Guest mode</span>
          )}
        </div>
      </header>

      <main className="layout">
        <section className="main-column">
          <div className="hero">
            <div>
              <span className="eyebrow">GOOD FOOD. ZERO GUESSWORK.</span>
              <h1>
                What are we<br/>
                <em>craving today?</em>
              </h1>
              <p>
                Discover local favourites and let Genie handle the details.
              </p>
            </div>

            <div className="hero-art">
              <span>✳</span>
              <div className="plate">🥗</div>
              <small>
                fresh picks<br/>
                for you
              </small>
            </div>
          </div>

          {!authed && (
            <section className="auth-card">
              <div className="section-head">
                <div>
                  <span className="eyebrow">YOUR GENIE PROFILE</span>
                  <h2>
                    {authMode === 'login'
                      ? 'Welcome back'
                      : 'Create your account'}
                  </h2>
                </div>

                <div className="tabs">
                  <button
                    className={authMode === 'login' ? 'active' : ''}
                    onClick={() => setAuthMode('login')}
                  >
                    Sign in
                  </button>

                  <button
                    className={authMode === 'signup' ? 'active' : ''}
                    onClick={() => setAuthMode('signup')}
                  >
                    Sign up
                  </button>
                </div>
              </div>

              <form onSubmit={authenticate} className="auth-form">
                <input
                  required
                  type="email"
                  placeholder="Email address"
                  value={auth.email}
                  onChange={e => setAuth({...auth, email: e.target.value})}
                />

                <input
                  required
                  type="password"
                  minLength="8"
                  placeholder="Password (8+ characters)"
                  value={auth.password}
                  onChange={e => setAuth({...auth, password: e.target.value})}
                />

                {authMode === 'signup' && (
                  <>
                    <input
                      required
                      placeholder="Full name"
                      value={auth.full_name}
                      onChange={e => setAuth({...auth, full_name: e.target.value})}
                    />

                    <input
                      required
                      placeholder="Delivery address"
                      value={auth.address}
                      onChange={e => setAuth({...auth, address: e.target.value})}
                    />

                    <div className="form-row">
                      <select
                        value={auth.city}
                        onChange={e => setAuth({...auth, city: e.target.value})}
                      >
                        {cities.map(c => (
                          <option key={c}>{c}</option>
                        ))}
                      </select>

                      <select
                        value={auth.diet}
                        onChange={e => setAuth({...auth, diet: e.target.value})}
                      >
                        <option value="veg">Vegetarian</option>
                        <option value="jain">Jain</option>
                        <option value="eggetarian">Eggetarian</option>
                        <option value="nonveg">Non-vegetarian</option>
                      </select>
                    </div>

                    <input
                      placeholder="Allergens (comma separated)"
                      value={auth.allergens}
                      onChange={e => setAuth({...auth, allergens: e.target.value})}
                    />

                    <input
                      type="number"
                      min="1"
                      placeholder="Default budget (₹)"
                      value={auth.default_budget}
                      onChange={e => setAuth({...auth, default_budget: e.target.value})}
                    />
                  </>
                )}

                <button className="btn primary" disabled={busy}>
                  {busy
                    ? 'Please wait…'
                    : authMode === 'login'
                      ? 'Sign in'
                      : 'Create profile'}
                </button>
              </form>
            </section>
          )}

          <section className="browse-section">
            <div className="section-head">
              <div>
                <span className="eyebrow">EXPLORE</span>
                <h2>Restaurants near your appetite</h2>
              </div>
              <span className="count">{restaurants.length} places</span>
            </div>

            <div className="filters">
              <select
                value={city}
                onChange={e => {
                  setCity(e.target.value);
                  loadRestaurants(e.target.value, cuisine)
                    .catch(x => setError(x.message));
                }}
              >
                {cities.map(c => (
                  <option key={c}>{c}</option>
                ))}
              </select>

              <input
                placeholder="Filter by cuisine…"
                value={cuisine}
                onChange={e => setCuisine(e.target.value)}
                onKeyDown={e =>
                  e.key === 'Enter' &&
                  loadRestaurants(city, cuisine).catch(x => setError(x.message))
                }
              />

              <button
                className="btn dark"
                onClick={() =>
                  loadRestaurants(city, cuisine).catch(e => setError(e.message))
                }
              >
                Search
              </button>
            </div>

            <div className="restaurant-grid">
              {restaurants.slice(0, 12).map(r => (
                <button
                  key={r.id}
                  className={`restaurant-card ${selected?.id === r.id ? 'selected' : ''}`}
                  onClick={() => openRestaurant(r)}
                >
                  <div className="restaurant-art">
                    <span>
                      {(r.cuisine || 'Food').slice(0, 1).toUpperCase()}
                    </span>
                    <small>{r.is_open ? 'OPEN' : 'CLOSED'}</small>
                  </div>

                  <div className="restaurant-info">
                    <b>{r.name}</b>
                    <span>{r.cuisine} · {r.city}</span>

                    <div className="meta">
                      <span>★ {Number(r.rating || 0).toFixed(1)}</span>
                      <span>
                        {'₹'.repeat(Math.max(1, Math.min(4, r.price_band || 1)))}
                      </span>
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </section>

          {selected && (
            <section className="menu-section">
              <div className="section-head">
                <div>
                  <span className="eyebrow">THE MENU</span>
                  <h2>{selected.name}</h2>
                  <p>{selected.description}</p>
                </div>

                <button
                  className="btn ghost"
                  onClick={() => setSelected(null)}
                >
                  Close
                </button>
              </div>

              <div className="dish-grid">
                {menu.map(d => (
                  <div className="dish-card" key={d.id}>
                    <div className="dish-top">
                      <span className={`diet-dot ${d.veg_type}`}/>
                      <b>{d.name}</b>
                      <strong>{money(d.price)}</strong>
                    </div>

                    <p>
                      {d.veg_type} · spice {d.spice_level}/5 · ★ {d.rating}
                    </p>

                    {d.allergens?.length > 0 && (
                      <small className="allergen">
                        Contains: {d.allergens.join(', ')}
                      </small>
                    )}

                    <button
                      className="btn primary compact"
                      disabled={!selected.is_open}
                      onClick={() => addDish(d)}
                    >
                      {selected.is_open ? '＋ Add to cart' : 'Currently closed'}
                    </button>
                  </div>
                ))}
              </div>
            </section>
          )}
        </section>

        <aside className="side-column">
          <section className="chat-card">
            <div className="chat-head">
              <div className="genie-avatar">✳</div>

              <div>
                <b>Genie assistant</b>
                <small><i/> ready to help</small>
              </div>

              <span className="live-tag">LIVE</span>
            </div>

            <div className="messages">
              {messages.map((m, i) => (
                <div key={i} className={`message ${m.role}`}>
                  <div className="bubble">{m.text}</div>
                </div>
              ))}

              {busy && (
                <div className="message assistant">
                  <div className="bubble typing">
                    Genie is thinking <span>•••</span>
                  </div>
                </div>
              )}

              <div ref={chatEnd}/>
            </div>

            <div className="suggestions">
              <button onClick={() => runPrompt('Find restaurants')}>
                Find restaurants
              </button>

              <button onClick={showCart}>
                View cart
              </button>

              <button onClick={doPreview} disabled={busy}>
                Checkout
              </button>
            </div>

            <form
              className="chat-input"
              onSubmit={e => {
                e.preventDefault();
                runPrompt(draft);
              }}
            >
              <input
                placeholder="Ask Genie anything…"
                value={draft}
                onChange={e => setDraft(e.target.value)}
              />

              <button
                disabled={busy || !draft.trim()}
                aria-label="Send"
              >
                ↑
              </button>
            </form>

            <div className="chat-note">
              Genie is powered by AI and connected to your Twiggy Commerce API.
            </div>
          </section>

          <section className="cart-card">
            <div className="section-head">
              <div>
                <span className="eyebrow">YOUR ORDER</span>
                <h2>
                  Cart <span className="count-bubble">{itemCount}</span>
                </h2>
              </div>

              <button className="text-button" onClick={showCart}>
                Refresh
              </button>
            </div>

            {!cart?.items?.length ? (
              <div className="empty-cart">
                <div>🛍️</div>
                <b>Your cart is waiting</b>
                <p>Add dishes from a restaurant to get started.</p>
              </div>
            ) : (
              <>
                <div className="cart-restaurant">{cart.restaurant_name}</div>

                {cart.items.map(it => (
                  <div className="cart-line" key={it.id}>
                    <div>
                      <b>{it.name}</b>
                      <small>
                        {it.quantity} × {money(it.unit_price)}
                      </small>
                    </div>

                    <strong>{money(it.line_total)}</strong>

                    <div className="qty-controls">
                      <button
                        onClick={async () => {
                          const c = await request(`/api/cart/items/${it.id}`, {
                            token,
                            method: 'PATCH',
                            body: JSON.stringify({
                              quantity: Math.max(0, it.quantity - 1)
                            })
                          });

                          setCart(c);
                        }}
                      >
                        −
                      </button>

                      <span>{it.quantity}</span>

                      <button
                        onClick={async () => {
                          const c = await request(`/api/cart/items/${it.id}`, {
                            token,
                            method: 'PATCH',
                            body: JSON.stringify({
                              quantity: it.quantity + 1
                            })
                          });

                          setCart(c);
                        }}
                      >
                        ＋
                      </button>
                    </div>
                  </div>
                ))}

                <div className="cart-total">
                  <span>Subtotal</span>
                  <b>{money(cart.subtotal)}</b>
                </div>

                <button
                  className="btn primary full"
                  onClick={doPreview}
                  disabled={busy}
                >
                  Review order <span>→</span>
                </button>
              </>
            )}
          </section>

          {order && (
            <section className="order-card">
              <span className="eyebrow">ORDER STATUS</span>
              <h2>{order.status}</h2>
              <p>
                Order ID: <b>{order.public_id}</b>
              </p>

              <button
                className="text-button"
                onClick={() => setTrackId(order.public_id)}
              >
                Use this ID to track
              </button>
            </section>
          )}

          <section className="track-card">
            <span className="eyebrow">ON ITS WAY?</span>
            <h2>Track an order</h2>

            <div className="track-input">
              <input
                placeholder="Enter order ID"
                value={trackId}
                onChange={e => setTrackId(e.target.value)}
              />

              <button onClick={() => trackOrder()}>
                Track
              </button>
            </div>
          </section>

          <section className="activity-card">
            <div className="section-head">
              <div>
                <span className="eyebrow">TRANSPARENCY</span>
                <h2>Recent actions</h2>
              </div>
            </div>

            {activity.length ? (
              activity.map(a => (
                <div className="activity-row" key={a.id}>
                  <span className="check">✓</span>

                  <div>
                    <b>{a.name}</b>
                    <small>
                      {a.detail || 'Commerce API request completed'}
                    </small>
                  </div>
                </div>
              ))
            ) : (
              <p className="muted">
                Tool activity will appear here as Genie works.
              </p>
            )}

            <small className="mcp-hint">
              MCP endpoint configured: {MCP_URL}
            </small>
          </section>
        </aside>
      </main>

      {error && (
        <div className="toast" role="alert">
          <span>{error}</span>
          <button onClick={() => setError('')}>×</button>
        </div>
      )}

      <footer>
        TWIGGY GENIE <span>·</span> Your AI-Powered Food Ordering Assistant
        <span>·</span> Made with ❤️ <span>·</span>
        <a
          href="https://github.com/RMaulika/twiggy-genie"
          target="_blank"
          rel="noopener noreferrer"
        >
          GitHub
        </a>
      </footer>
    </div>
  );
}
