"use client";

import { useCallback, useEffect, useState } from "react";
import type { QueryHistoryItem } from "@/types/querypilot";

const STORAGE_KEY = "qp_query_history_v1";
const MAX_HISTORY_ITEMS = 30;

export function useLocalHistory() {
  const [history, setHistory] = useState<QueryHistoryItem[]>([]);

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) {
          setHistory(parsed.slice(0, MAX_HISTORY_ITEMS));
        }
      }
    } catch {
      // Ignore malformed storage
    }
  }, []);

  const addHistoryItem = useCallback((item: Omit<QueryHistoryItem, "id" | "timestamp">) => {
    const newItem: QueryHistoryItem = {
      ...item,
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
      timestamp: new Date().toISOString(),
    };
    setHistory((prev) => {
      const filtered = prev.filter(
        (existing) =>
          existing.sql_query.trim() !== newItem.sql_query.trim() ||
          existing.question.trim() !== newItem.question.trim()
      );
      const next = [newItem, ...filtered].slice(0, MAX_HISTORY_ITEMS);
      try {
        window.localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      } catch {
        // Ignore storage quota errors
      }
      return next;
    });
  }, []);

  const clearHistory = useCallback(() => {
    setHistory([]);
    try {
      window.localStorage.removeItem(STORAGE_KEY);
    } catch {
      // Ignore storage errors
    }
  }, []);

  return { history, addHistoryItem, clearHistory };
}
