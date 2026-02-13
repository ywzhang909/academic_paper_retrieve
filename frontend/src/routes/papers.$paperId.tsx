import { createFileRoute } from '@tanstack/react-router'
import { PaperDetail } from '@/pages/PaperDetail'

export const Route = createFileRoute('/papers/$paperId')({
  component: PaperDetail,
  loader: async ({ params, context: { queryClient } }) => {
    return queryClient.ensureQueryData({
      queryKey: ['paper', params.paperId],
      queryFn: async () => {
        const response = await fetch(`/api/v1/papers/${params.paperId}`)
        return response.json()
      },
    })
  },
})
