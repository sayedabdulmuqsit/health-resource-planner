module.exports = async (req, res) => {
  if (req.method !== "POST") return res.status(405).json({ error: "Use POST." });
  const q = String(req.body?.question || "").slice(0, 500);
  const ctx = JSON.stringify(req.body?.context || {}).slice(0, 12000);
  const key = process.env.GROQ_API_KEY;
  if (!q.trim()) return res.status(400).json({ error: "Please type a question." });
  if (!key) return res.status(500).json({ error: "GROQ_API_KEY is not set on the server." });
  try {
    const r = await fetch("https://api.groq.com/openai/v1/chat/completions", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${key}` },
      body: JSON.stringify({
        model: process.env.GROQ_MODEL || "openai/gpt-oss-120b",
        temperature: 0.2,
        max_completion_tokens: 1024,
        reasoning_effort: "low",
        messages: [
          { role: "system", content: "You help hospital planners read a resource-planning summary. Use ONLY the numbers in the JSON provided. If the answer is not in the numbers, say so. Do not give clinical advice or invent figures. Be brief: at most 5 short sentences or bullets, plain language." },
          { role: "user", content: `Planner numbers (JSON):\n${ctx}\n\nQuestion: ${q}` }
        ]
      })
    });
    const out = await r.json();
    if (!r.ok) return res.status(502).json({ error: out.error?.message || "Groq request failed." });
    res.status(200).json({ answer: out.choices[0].message.content.replace(/\*\*/g, "") });
  } catch (e) {
    res.status(502).json({ error: "Assistant request failed." });
  }
};