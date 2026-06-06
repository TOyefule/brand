import client from './client'

export const getProfile = (username) => client.get(`/users/${username}`).then(r => r.data)
export const follow = (id) => client.post(`/users/${id}/follow`).then(r => r.data)
export const unfollow = (id) => client.delete(`/users/${id}/follow`).then(r => r.data)
export const updateProfile = (data) => client.patch('/users/me', data).then(r => r.data)
export const updateAvatar = (file) => {
  const form = new FormData()
  form.append('file', file)
  return client.post('/users/me/avatar', form).then(r => r.data)
}
