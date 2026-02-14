import { createFileRoute } from '@tanstack/react-router'
import { PaperDetail } from '@/pages/PaperDetail'

export const Route = createFileRoute('/papers/$paperId')({
  component: PaperDetail,
})
