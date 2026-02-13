import { createFileRoute } from '@tanstack/react-router'
import { Library } from '@/pages/Library'

export const Route = createFileRoute('/library')({
  component: Library,
  loader: async ({ context: { queryClient } }) => {
    // Prefetch papers data
    return queryClient.ensureQueryData({
      queryKey: ['papers'],
      queryFn: async () => {
        const response = await fetch('/api/v1/papers')
        return response.json()
      },
    })
  },
})
