export default async function handler(req, res) {
  if (req.method !== "POST") return res.status(405).end();
  const { model, messages, tools } = req.body;
  const r = await fetch("https://api.groq.com/openai/v1/chat/completions", {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${process.env.GROQ_API_KEY}` },
    body: JSON.stringify({ model, messages, tools, max_completion_tokens: 1024 })
  });
  res.status(r.status).json(await r.json());
}