import { useEffect, useState } from 'react';
import './index.css';

function App() {
  const [summary, setSummary] = useState(null);
  const [exceptions, setExceptions] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [sumRes, excRes] = await Promise.all([
          fetch('http://127.0.0.1:8000/summary'),
          fetch('http://127.0.0.1:8000/exceptions')
        ]);
        if (sumRes.ok && excRes.ok) {
          setSummary(await sumRes.json());
          setExceptions(await excRes.json());
        } else {
          console.error("Failed to fetch data");
        }
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) {
    return <div className="loading">Loading Reconciliation Data...</div>;
  }

  return (
    <div className="container">
      <header className="header">
        <h1>Transaction Reconciliation Dashboard</h1>
        <p className="subtitle">January 2025 Period</p>
      </header>
      
      <section className="summary-cards">
        <div className="card positive">
          <h3>Total Platform Returns</h3>
          <p>₹{summary?.total_platform_amount}</p>
        </div>
        <div className="card neutral">
          <h3>Total Bank Settlements</h3>
          <p>₹{summary?.total_bank_settlement_amount}</p>
        </div>
        <div className={`card ${summary?.net_difference === 0 ? 'success' : 'alert'}`}>
          <h3>Net Difference</h3>
          <p>₹{summary?.net_difference}</p>
        </div>
      </section>

      <section className="exceptions">
        <h2>Exception Highlights</h2>
        {exceptions && Object.entries(exceptions).map(([type, records]) => (
          records && records.length > 0 && (
            <div key={type} className="exception-group">
              <h3 className="group-title">{type.replace('_', ' ').toUpperCase()} ({records.length})</h3>
              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      {Object.keys(records[0]).map(k => <th key={k}>{k}</th>)}
                    </tr>
                  </thead>
                  <tbody>
                    {records.map((rec, i) => (
                      <tr key={i}>
                        {Object.values(rec).map((val, idx) => <td key={idx}>{val}</td>)}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )
        ))}
        {exceptions && Object.values(exceptions).every(val => !val || val.length === 0) && (
          <div className="all-clear">No Exceptions Found - Books Reconciled.</div>
        )}
      </section>
    </div>
  );
}

export default App;
