import { useEffect, useState } from 'react'
import { Pencil, Trash2, Search } from 'lucide-react'
import { ENTITIES } from '../config/entities'
import { getRows, addRow, updateRow, deleteRow } from '../api/entitiesApi'
import Topbar from '../components/Topbar'
import Modal from '../components/Modal'
import StatusBadge from '../components/StatusBadge'

const PAGE_SIZE = 5

// ONE page for all admin tables (patients, praticiens, salles...).
// The columns and the form come from config/entities.js
export default function EntityPage({ entity }) {
    // key={entity} = when we switch to another table, React starts a NEW clean page.
    // (Without it, the old rows would be shown with the new columns and crash.)
    return <EntityContent key={entity} entity={entity} />
}

function EntityContent({ entity }) {
    const config = ENTITIES[entity]

    const [rows, setRows] = useState([])
    const [search, setSearch] = useState('')
    const [page, setPage] = useState(1)

    const [showForm, setShowForm] = useState(false) // is the popup open?
    const [editingId, setEditingId] = useState(null) // null = we are adding a new row
    const [form, setForm] = useState({})
    const [error, setError] = useState('')

    async function loadRows() {
        const data = await getRows(entity)
        setRows(data)
    }

    // Runs once when the page opens: load the rows
    useEffect(() => {
        loadRows()
    }, [])

    // ----- search + pagination -----
    const filteredRows = rows.filter((row) =>
        Object.values(row).join(' ').toLowerCase().includes(search.toLowerCase())
    )
    const totalPages = Math.max(1, Math.ceil(filteredRows.length / PAGE_SIZE))
    const currentPage = Math.min(page, totalPages)
    const visibleRows = filteredRows.slice((currentPage - 1) * PAGE_SIZE, currentPage * PAGE_SIZE)

    // ----- open the form -----
    function openAdd() {
        // Start with an empty form: toggle = false, select = first option, others = ''
        const emptyForm = {}
        config.fields.forEach((field) => {
            if (field.type === 'toggle') emptyForm[field.key] = false
            else if (field.type === 'select') emptyForm[field.key] = field.options[0]
            else emptyForm[field.key] = ''
        })
        setForm(emptyForm)
        setEditingId(null)
        setError('')
        setShowForm(true)
    }

    function openEdit(row) {
        setForm({ ...row }) // copy of the row
        setEditingId(row.id)
        setError('')
        setShowForm(true)
    }

    // ----- save / delete -----
    async function handleSave() {
        // 1. check the required fields
        for (const field of config.fields) {
            const hidden = field.onlyOnAdd && editingId !== null
            if (field.required && !hidden && !form[field.key]) {
                setError('Le champ « ' + field.label + ' » est obligatoire.')
                return
            }
        }
        // 2. check the special rule of this table (example: fin > début)
        if (config.validate) {
            const problem = config.validate(form)
            if (problem) {
                setError(problem)
                return
            }
        }
        // 3. number fields must be saved as numbers
        const data = { ...form }
        config.fields.forEach((field) => {
            if (field.type === 'number') data[field.key] = Number(data[field.key])
        })

        if (editingId === null) {
            await addRow(entity, { ...config.newDefaults, ...data })
        } else {
            await updateRow(entity, editingId, data)
        }
        setShowForm(false)
        loadRows()
    }

    async function handleDelete(row) {
        if (window.confirm('Supprimer cet enregistrement ?')) {
            await deleteRow(entity, row.id)
            loadRows()
        }
    }

    // ----- how to show one cell of the table -----
    function renderCell(column, row) {
        const value = row[column.key]
        if (value === null || value === undefined || value === '') return '—'
        if (column.type === 'bold') return <span className="bold">{value}</span>
        if (column.type === 'yesno') return value ? <span className="yes">Oui</span> : <span className="no">Non</span>
        if (column.type === 'status') return <StatusBadge statut={value} />
        if (column.type === 'datetime') return String(value).replace('T', ' ')
        return value
    }

    // ----- how to show one field of the form -----
    function renderField(field) {
        const value = form[field.key]

        if (field.type === 'toggle') {
            return (
                <div className="toggle-row">
                    <div>
                        <div className="toggle-title">{field.label}</div>
                        <div className="toggle-hint">{field.hint}</div>
                    </div>
                    <button
                        type="button"
                        className={value ? 'toggle-switch on' : 'toggle-switch'}
                        onClick={() => setForm({ ...form, [field.key]: !value })}
                    >
                        <span className="toggle-knob"></span>
                    </button>
                </div>
            )
        }

        return (
            <>
                <label className="label">{field.label}</label>
                {field.type === 'textarea' && (
                    <textarea
                        className="input textarea"
                        rows="3"
                        placeholder={field.placeholder}
                        value={value}
                        onChange={(e) => setForm({ ...form, [field.key]: e.target.value })}
                    />
                )}
                {field.type === 'select' && (
                    <select
                        className="input"
                        value={value}
                        onChange={(e) => setForm({ ...form, [field.key]: e.target.value })}
                    >
                        {field.options.map((option) => (
                            <option key={option} value={option}>{option}</option>
                        ))}
                    </select>
                )}
                {/* text, number, password, datetime-local */}
                {['text', 'number', 'password', 'datetime-local'].includes(field.type) && (
                    <input
                        type={field.type}
                        className="input"
                        placeholder={field.placeholder}
                        value={value}
                        onChange={(e) => setForm({ ...form, [field.key]: e.target.value })}
                    />
                )}
            </>
        )
    }

    return (
        <>
            <Topbar title={config.title}>
                <button className="btn btn-primary" onClick={openAdd}>+ Ajouter</button>
            </Topbar>

            <div className="page-body">
                <div className="search-bar">
                    <div className="search-box">
                        <input
                            type="text"
                            className="input"
                            placeholder={config.searchPlaceholder}
                            value={search}
                            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
                        />
                        <Search size={16} />
                    </div>
                    <span className="count-text">{filteredRows.length} enregistrements</span>
                </div>

                <div className="card" style={{ overflow: 'hidden' }}>
                    <div className="table-wrap">
                        <table className="table">
                            <thead>
                                <tr>
                                    {config.columns.map((column) => (
                                        <th key={column.key}>{column.label}</th>
                                    ))}
                                    <th className="text-right">Actions</th>
                                </tr>
                            </thead>
                            <tbody key={`${entity}-${currentPage}`}>
                                {visibleRows.length === 0 && (
                                    <tr>
                                        <td className="empty-row" colSpan={config.columns.length + 1}>Aucun résultat</td>
                                    </tr>
                                )}
                                {visibleRows.map((row) => (
                                    <tr key={`${currentPage}-${row.id}`}>
                                        {config.columns.map((column) => (
                                            <td key={column.key}>{renderCell(column, row)}</td>
                                        ))}
                                        <td className="text-right">
                                            <button className="icon-btn" title="Modifier" onClick={() => openEdit(row)}>
                                                <Pencil size={14} />
                                            </button>{' '}
                                            <button className="icon-btn danger" title="Supprimer" onClick={() => handleDelete(row)}>
                                                <Trash2 size={14} />
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>

                    <div className="pagination">
                        <span className="count-text">
                            Page {currentPage} sur {totalPages}
                        </span>
                        <div className="pagination-buttons">
                            <button
                                className="btn btn-secondary btn-small"
                                disabled={currentPage === 1}
                                onClick={() => setPage(currentPage - 1)}
                            >
                                Précédent
                            </button>
                            <button
                                className="btn btn-secondary btn-small"
                                disabled={currentPage === totalPages}
                                onClick={() => setPage(currentPage + 1)}
                            >
                                Suivant
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            {/*popup */}
            {showForm && (
                <Modal
                    title={editingId === null ? config.addTitle : config.editTitle}
                    onClose={() => setShowForm(false)}
                    onSave={handleSave}
                >
                    {error && <div className="error-box">{error}</div>}

                    {config.fields
                        .filter((field) => !(field.onlyOnAdd && editingId !== null))
                        .map((field) => (
                            <div key={field.key}>{renderField(field)}</div>
                        ))}
                </Modal>
            )}
        </>
    )
}
