interface Props {
  grade: number;
  onChange: (g: number) => void;
}

export default function GradeSelector({ grade, onChange }: Props) {
  return (
    <div className="grades" role="group" aria-label="తరగతి">
      <span className="grades-label">తరగతి</span>
      {Array.from({ length: 10 }, (_, i) => i + 1).map((g) => (
        <button
          key={g}
          className="grade"
          aria-pressed={g === grade}
          onClick={() => onChange(g)}
        >
          {g}
        </button>
      ))}
    </div>
  );
}
