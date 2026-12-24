import { useEffect, useState } from "react";
import "./styles.css";

const API_URL = "http://127.0.0.1:8002/products/";

export default function App() {
  const [items, setItems] = useState([]);
  const [sorting, setSorting] = useState("");
  const [form, setForm] = useState({ title: "", size: "", price: "" });
  const [editingId, setEditingId] = useState(null);
  const [error, setError] = useState("");

  async function loadProducts(sortValue = sorting) {
    setError("");
    const url = sortValue ? `${API_URL}?sorting=${sortValue}` : API_URL;
    const res = await fetch(url);
    if (!res.ok) {
      setError("Не удалось загрузить каталог");
      return;
    }
    setItems(await res.json());
  }

  useEffect(() => {
    loadProducts(sorting);
  }, [sorting]);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");

    const payload = {
      title: form.title.trim(),
      size: Number(form.size),
      price: Number(form.price),
    };

    const targetUrl = editingId ? `${API_URL}${editingId}` : API_URL;
    const method = editingId ? "PUT" : "POST";

    const res = await fetch(targetUrl, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      setError("Ошибка сохранения товара");
      return;
    }

    setForm({ title: "", size: "", price: "" });
    setEditingId(null);
    await loadProducts();
  }

  function startEdit(item) {
    setEditingId(item.id);
    setForm({
      title: item.title,
      size: String(item.size),
      price: String(item.price),
    });
  }

  async function handleDelete(id) {
    setError("");
    const res = await fetch(`${API_URL}${id}`, { method: "DELETE" });
    if (!res.ok) {
      setError("Не удалось удалить товар");
      return;
    }
    if (editingId === id) {
      setEditingId(null);
      setForm({ title: "", size: "", price: "" });
    }
    await loadProducts();
  }

  return (
    <main className="page">
      <header className="header">
        <h1>Каталог обуви</h1>
        <div className="controls">
          <select value={sorting} onChange={(e) => setSorting(e.target.value)}>
            <option value="">Без сортировки</option>
            <option value="asc">Название: А–Я</option>
            <option value="desc">Название: Я–А</option>
          </select>
        </div>
      </header>

      <form className="card form" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Модель"
          value={form.title}
          onChange={(e) => setForm({ ...form, title: e.target.value })}
          required
        />
        <input
          type="number"
          step="0.5"
          placeholder="Размер"
          value={form.size}
          onChange={(e) => setForm({ ...form, size: e.target.value })}
          required
        />
        <input
          type="number"
          step="0.01"
          placeholder="Цена"
          value={form.price}
          onChange={(e) => setForm({ ...form, price: e.target.value })}
          required
        />
        <button type="submit">{editingId ? "Сохранить" : "Добавить"}</button>
        {editingId && (
          <button
            type="button"
            className="secondary"
            onClick={() => {
              setEditingId(null);
              setForm({ title: "", size: "", price: "" });
            }}
          >
            Отмена
          </button>
        )}
      </form>

      {error && <p className="error">{error}</p>}

      <table className="table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Модель</th>
            <th>Размер</th>
            <th>Цена</th>
            <th>Действия</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id}>
              <td>{item.id}</td>
              <td>{item.title}</td>
              <td>{item.size}</td>
              <td>{item.price} ₽</td>
              <td className="actions">
                <button type="button" onClick={() => startEdit(item)}>
                  Изменить
                </button>
                <button
                  type="button"
                  className="danger"
                  onClick={() => handleDelete(item.id)}
                >
                  Удалить
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}