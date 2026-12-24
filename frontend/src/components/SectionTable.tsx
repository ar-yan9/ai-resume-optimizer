import type { Section } from '../types'

export function SectionTable({ sections }: { sections: Section[] }) {
  if (sections.length === 0) {
    return (
      <section className="card">
        <h2>Resume sections</h2>
        <p className="muted">
          No section headings were recognised. Plain headings such as Experience, Skills and
          Education make a resume easier to read for people and for software.
        </p>
      </section>
    )
  }

  return (
    <section className="card">
      <h2>Resume sections</h2>
      <table className="sections">
        <thead>
          <tr>
            <th scope="col">Section</th>
            <th scope="col">Words</th>
            <th scope="col">Job keywords inside</th>
          </tr>
        </thead>
        <tbody>
          {sections.map((section) => (
            <tr key={section.name}>
              <th scope="row">{section.label}</th>
              <td>{section.word_count}</td>
              <td>{section.matched_keywords}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="muted">
        Sections come from the resume's own headings. Text before the first heading is treated as
        the contact header.
      </p>
    </section>
  )
}
