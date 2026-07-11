import api from './api'

type AuthPayload = {
  email: string
  password: string
}

type RegisterPayload = AuthPayload & {
  organization_name: string
}

type AuthResponse = {
  access_token: string
  token_type: string
}

export async function login(payload: AuthPayload): Promise<string> {
  const response = await api.post<AuthResponse>('/auth/login', payload)
  return response.data.access_token
}

export async function register(payload: RegisterPayload): Promise<string> {
  const response = await api.post<AuthResponse>('/auth/register', payload)
  return response.data.access_token
}
