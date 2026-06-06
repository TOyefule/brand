import client from './client'

export const getInbox = () => client.get('/conversations').then(r => r.data)
export const getMessages = (id, cursor) =>
  client.get(`/conversations/${id}/messages`, { params: cursor ? { cursor } : {} }).then(r => r.data)
export const markRead = (id) => client.post(`/conversations/${id}/read`).then(r => r.data)
