"use client";

import { BookOpen, Loader2, TriangleAlert } from "lucide-react";
import { useEffect, useState } from "react";

import { getTeachingLessons } from "@/lib/api";
import type { TeachingLesson } from "@/lib/types";

export function ClassroomLessons() {
  const [lessons, setLessons] = useState<TeachingLesson[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadLessons() {
      try {
        const payload = await getTeachingLessons();
        setLessons(payload.lessons);
      } catch (caught) {
        setError(caught instanceof Error ? caught.message : "Could not load teaching lessons.");
      } finally {
        setLoading(false);
      }
    }

    void loadLessons();
  }, []);

  return (
    <section className="section" aria-labelledby="lessons-title">
      <div className="sectionHeading">
        <p className="eyebrow">FastAPI teaching content</p>
        <h2 id="lessons-title">Lesson metadata loaded from `/api/v1/teaching/lessons`.</h2>
      </div>
      {loading ? (
        <div className="notice">
          <Loader2 size={18} aria-hidden="true" />
          <span>Loading lessons...</span>
        </div>
      ) : null}
      {error ? (
        <div className="notice errorNotice">
          <TriangleAlert size={18} aria-hidden="true" />
          <span>{error}</span>
        </div>
      ) : null}
      <div className="cardGrid three">
        {lessons.map((lesson) => (
          <article className="card lessonCard" key={lesson.lesson_id}>
            <BookOpen size={22} aria-hidden="true" />
            <h3>{lesson.title}</h3>
            <p>{lesson.objective}</p>
            <ul className="plainList">
              {lesson.key_points.slice(0, 2).map((point) => (
                <li key={point}>{point}</li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    </section>
  );
}
