import { Fragment, useEffect, useState } from "react";
import * as api from "./api";

function PageEditor({ token, page, onChanged }) {
  const [text, setText] = useState(page.text);
  const [msg, setMsg] = useState("");

  async function save() {
    try {
      await api.savePage(token, page.id, text);
      setMsg("Saved. Click Re-index to apply.");
      onChanged();
    } catch (e) {
      setMsg(e.message);
    }
  }

  return (
    <div className="question">
      <b>Page {page.page_number}</b>{" "}
      <span className="source">
        {page.ocr_confidence == null
          ? "(text read directly from the PDF)"
          : `(OCR confidence ${page.ocr_confidence.toFixed(0)}/100)`}
      </span>
      <textarea
        style={{ minHeight: 160 }}
        value={text}
        onChange={(e) => setText(e.target.value)}
      />
      <div className="row">
        <button className="secondary" onClick={save}>Save page text</button>
        {msg && <span className="source">{msg}</span>}
      </div>
    </div>
  );
}

export default function Documents({ token, refreshKey }) {
  const [docs, setDocs] = useState([]);
  const [open, setOpen] = useState(null); // { doc, pages } or null
  const [msg, setMsg] = useState("");

  async function load() {
    setDocs(await api.listDocuments(token));
  }

  useEffect(() => {
    load().catch((e) => setMsg(e.message));
  }, [refreshKey]);

  async function review(doc) {
    setMsg("");
    try {
      setOpen({ doc, pages: await api.getPages(token, doc.id) });
    } catch (e) {
      setMsg(e.message);
    }
  }

  async function reindex(doc) {
    setMsg("Re-indexing...");
    try {
      const r = await api.reindexDocument(token, doc.id);
      setMsg(`Re-indexed "${doc.title}": ${r.chunks} chunks.`);
      load();
    } catch (e) {
      setMsg(e.message);
    }
  }

  async function remove(doc) {
    if (!window.confirm(`Delete "${doc.title}" and its indexed text?`)) return;
    await api.deleteDocument(token, doc.id);
    if (open?.doc.id === doc.id) setOpen(null);
    load();
  }

  return (
    <div className="card">
      <h2>Your documents</h2>
      {docs.length === 0 && <p className="empty">No documents yet. Upload one above.</p>}

      {docs.map((d) => {
        const isOpen = open?.doc.id === d.id;
        return (
          <Fragment key={d.id}>
            <div className="item">
              <div className="item-title">
                {d.title}
                <small>{d.pages} page(s) · {d.status}</small>
              </div>
              <button onClick={() => (isOpen ? setOpen(null) : review(d))}>
                {isOpen ? "Hide text" : "Review text"}
              </button>
              <button className="secondary" onClick={() => reindex(d)}>Re-index</button>
              <button className="danger" onClick={() => remove(d)}>Delete</button>
            </div>

            {isOpen && (
              <div className="open-quiz">
                {open.pages.map((p) => (
                  <PageEditor key={p.id} token={token} page={p} onChanged={load} />
                ))}
                <div className="row">
                  <button className="secondary" onClick={() => setOpen(null)}>Hide text</button>
                </div>
              </div>
            )}
          </Fragment>
        );
      })}

      {msg && <p className="ok">{msg}</p>}
    </div>
  );
}