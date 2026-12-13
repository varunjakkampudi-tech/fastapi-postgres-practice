import React, { useEffect, useState, useMemo } from "react";
import axios from "axios";
import "./App.css";
import TaglineSection from "./TaglineSection";
import { createProductsApi, productErrorMessage } from "./products-api.mjs";

const api = createProductsApi(axios.create({
  baseURL: process.env.NODE_ENV === "production" ? "" : "http://127.0.0.1:8000",
}));

const emptyEditor = () => ({
  editId: null,
  form: { id: "", title: "", price: "", quantity: "" },
});

function App() {
  const [products, setProducts] = useState([]);
  const [{ form, editId }, setEditor] = useState(emptyEditor);
  const isEditing = editId !== null;
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [filter, setFilter] = useState("");
  const [sortField, setSortField] = useState("id");
  const [sortDirection, setSortDirection] = useState("asc");

  // Auto-dismiss messages after 5 seconds
  useEffect(() => {
    if (message) {
      const timer = setTimeout(() => {
        setMessage("");
      }, 5000);
      return () => clearTimeout(timer);
    }
  }, [message]);

  useEffect(() => {
    if (error) {
      const timer = setTimeout(() => {
        setError("");
      }, 5000);
      return () => clearTimeout(timer);
    }
  }, [error]);

  // Fetch all products
  const fetchProducts = async () => {
    setLoading(true);
    try {
      const res = await api.list();
      setProducts(res.data);
      setError("");
    } catch (err) {
      setError("Failed to fetch products");
    }
    setLoading(false);
  };

  useEffect(() => {
    // Inline initial fetch to avoid referencing external deps
    const run = async () => {
      setLoading(true);
      try {
        const res = await api.list();
        setProducts(res.data);
        setError("");
      } catch (err) {
        setError("Failed to fetch products");
      }
      setLoading(false);
    };
    run();
  }, []);

  // Handle sorting
  const handleSort = (field) => {
    if (sortField === field) {
      setSortDirection(sortDirection === "asc" ? "desc" : "asc");
    } else {
      setSortField(field);
      setSortDirection("asc");
    }
  };

  // Derived list with filter and sorting
  const filteredProducts = useMemo(() => {
    let filtered = [...products];
    
    // Apply filter
    const q = filter.trim().toLowerCase();
    if (q) {
      filtered = products.filter((p) =>
        String(p.id).includes(q) ||
        p.title.toLowerCase().includes(q)
      );
    }
    
    // Apply sorting
    return filtered.sort((a, b) => {
      let aVal = a[sortField];
      let bVal = b[sortField];
      
      // Handle numeric fields
      if (sortField === "id" || sortField === "price" || sortField === "quantity") {
        aVal = Number(aVal);
        bVal = Number(bVal);
      } else {
        // Handle string fields
        aVal = String(aVal).toLowerCase();
        bVal = String(bVal).toLowerCase();
      }
      
      if (aVal < bVal) return sortDirection === "asc" ? -1 : 1;
      if (aVal > bVal) return sortDirection === "asc" ? 1 : -1;
      return 0;
    });
  }, [products, filter, sortField, sortDirection]);

  // Handle form input
  const handleChange = (e) => {
    const { name, value } = e.target;
    setEditor((editor) => ({ ...editor, form: { ...editor.form, [name]: value } }));
  };

  // Reset form
  const resetForm = () => {
    setEditor(emptyEditor());
  };

  // Create or update product
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage("");
    setError("");
    try {
      if (isEditing) {
        await api.update(editId, form);
        setMessage("Product updated successfully");
      } else {
        await api.create(form);
        setMessage("Product created successfully");
      }
      resetForm();
      await fetchProducts();
    } catch (err) {
      setError(productErrorMessage(err, "Operation failed"));
    }
    setLoading(false);
  };

  // Edit product
  const handleEdit = (product) => {
    setEditor({
      editId: product.id,
      form: {
        id: product.id,
        title: product.title,
        price: product.price,
        quantity: product.quantity,
      },
    });
    setMessage("");
    setError("");
  };

  // Delete product
  const handleDelete = async (id) => {
    const ok = window.confirm("Delete this product?");
    if (!ok) return;
    setLoading(true);
    setMessage("");
    setError("");
    try {
      await api.remove(id);
      setEditor((editor) => editor.editId === id ? emptyEditor() : editor);
      setMessage("Product deleted successfully");
      await fetchProducts();
    } catch (err) {
      setError(productErrorMessage(err, "Delete failed"));
    }
    setLoading(false);
  };

  const currency = (n) =>
    typeof n === "number" ? n.toFixed(2) : Number(n || 0).toFixed(2);

  return (
    <div className="app-bg">
      <header className="topbar">
        <div className="brand">
          <span className="brand-badge">📦</span>
          <h1>FastAPI</h1>
        </div>
        <div className="top-actions">
          <button className="btn btn-light" onClick={fetchProducts} disabled={loading}>
            Refresh
          </button>
        </div>
      </header>

      <div className="container">
        <div className="stats">
          <div className="chip">Total: {products.length}</div>
          <div className="search catalog-field">
            <label htmlFor="catalog-search">Search products</label>
            <input
              id="catalog-search"
              type="text"
              placeholder="Search by ID or title..."
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
            />
          </div>
        </div>

        <div className="content-grid">
          <div className="card form-card">
            <h2>{isEditing ? "Edit Product" : "Add Product"}</h2>
            <form onSubmit={handleSubmit} className="product-form">
              <div className="catalog-field">
                <label htmlFor="product-id">Product ID</label>
                <input
                  id="product-id"
                  type="number"
                  name="id"
                  value={form.id}
                  onChange={handleChange}
                  required
                  disabled={isEditing}
                />
              </div>
              <div className="catalog-field">
                <label htmlFor="product-title">Title</label>
                <input
                  id="product-title"
                  type="text"
                  name="title"
                  value={form.title}
                  onChange={handleChange}
                  required
                />
              </div>
              <div className="catalog-field">
                <label htmlFor="product-price">Price</label>
                <input
                  id="product-price"
                  type="number"
                  name="price"
                  value={form.price}
                  onChange={handleChange}
                  required
                  step="0.01"
                />
              </div>
              <div className="catalog-field">
                <label htmlFor="product-quantity">Quantity</label>
                <input
                  id="product-quantity"
                  type="number"
                  name="quantity"
                  value={form.quantity}
                  onChange={handleChange}
                  required
                />
              </div>
              <div className="form-actions">
                <button className="btn" type="submit" disabled={loading}>
                  {isEditing ? "Update" : "Add"}
                </button>
                {isEditing && (
                  <button
                    className="btn btn-secondary"
                    type="button"
                    onClick={() => {
                      resetForm();
                      setMessage("");
                      setError("");
                    }}
                  >
                    Cancel
                  </button>
                )}
              </div>
            </form>
            <div role="status" aria-atomic="true" className={message ? "success-msg" : undefined}>
              {message}
            </div>
            <div role="alert" aria-atomic="true" className={error ? "error-msg" : undefined}>
              {error}
            </div>
          </div>
          
          <TaglineSection />

          <div className="card list-card">
            <h2 id="products-heading">Products</h2>
            {loading ? (
              <div className="loader">Loading...</div>
            ) : (
              <div className="scroll-x" role="region" aria-labelledby="products-heading" tabIndex={0}>
                <table className="product-table">
                  <thead>
                    <tr>
                      {[
                        ["id", "ID"],
                        ["title", "Title"],
                        ["price", "Price"],
                        ["quantity", "Quantity"],
                      ].map(([field, label]) => {
                        const direction = sortField === field ? sortDirection : null;
                        const ariaSort = direction === "asc" ? "ascending" :
                          direction === "desc" ? "descending" : undefined;
                        return (
                          <th
                            key={field}
                            scope="col"
                            className="sortable"
                            aria-sort={ariaSort}
                          >
                            <button
                              className="sort-button"
                              type="button"
                              onClick={() => handleSort(field)}
                            >
                              {label}
                              {direction && (
                                <span aria-hidden="true">{direction === "asc" ? " ↑" : " ↓"}</span>
                              )}
                            </button>
                          </th>
                        );
                      })}
                      <th scope="col">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredProducts.map((p) => (
                      <tr key={p.id}>
                        <td>{p.id}</td>
                        <td className="name-cell">{p.title}</td>
                        <td className="price-cell">${currency(p.price)}</td>
                        <td>
                          <span className="qty-badge">{p.quantity}</span>
                        </td>
                        <td>
                          <div className="row-actions">
                            <button className="btn btn-edit" onClick={() => handleEdit(p)}>
                              Edit
                            </button>
                            <button className="btn btn-delete" onClick={() => handleDelete(p.id)}>
                              Delete
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                    {filteredProducts.length === 0 && (
                      <tr>
                        <td colSpan={5} className="empty">
                          No products found.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
