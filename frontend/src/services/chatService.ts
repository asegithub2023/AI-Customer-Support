import api from './api'

type ChatResponse = {
  answer: string
  sources: string[]
  organization_id: number
}

export async function askQuestion(question: string): Promise<ChatResponse> {
  const response = await api.post<ChatResponse>('/chat/chat', { question })
  return response.data
}
