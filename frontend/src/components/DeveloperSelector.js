import React from "react";

export default function DeveloperSelector({ developers, selected, onChange }) {
  const handleChange = (e) => {
    const dev = developers.find(d => d.developer_id === e.target.value);
    onChange(dev);
  };

  return (
    <div className="dev-selector">
      <label htmlFor="dev-select">Developer</label>
      <select
        id="dev-select"
        value={selected?.developer_id || ""}
        onChange={handleChange}
      >
        {developers.map(d => (
          <option key={d.developer_id} value={d.developer_id}>
            {d.developer_name} — {d.team_name} ({d.level})
          </option>
        ))}
      </select>
    </div>
  );
}
