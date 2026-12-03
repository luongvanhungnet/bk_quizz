import {cleanup,render,screen} from '@testing-library/react';
import {QueryClient,QueryClientProvider} from '@tanstack/react-query';
import {afterEach,expect,it,vi} from 'vitest';
import {generationResultsApi} from '../../api/generationResults';
import {GenerationResultsPanel} from './GenerationResultsPanel';
vi.mock('../../auth/AuthProvider',()=>({useAuth:()=>({user:{id:'owner'}})}));
afterEach(()=>{cleanup();vi.restoreAllMocks();});
it('displays malformed AI output verbatim instead of hiding a failed generation',async()=>{
 const item={id:'run',quizId:null,modelId:'sft',title:'Lượt bị lỗi',origin:'colab/result.json',parseStatus:'INVALID_FORMAT',errorMessage:'Invalid JSON',rawLength:23,questionCount:0,createdAt:'2026-11-12T00:00:00Z'};
 vi.spyOn(generationResultsApi,'models').mockResolvedValue([]);
 vi.spyOn(generationResultsApi,'list').mockResolvedValue({items:[item],total:1,page:0,size:20});
 vi.spyOn(generationResultsApi,'detail').mockResolvedValue({item,raw:'{"question":"bị cắt',questions:[],metadata:{}});
 render(<QueryClientProvider client={new QueryClient({defaultOptions:{queries:{retry:false}}})}><GenerationResultsPanel/></QueryClientProvider>);
 expect(await screen.findByText('{"question":"bị cắt')).toBeInTheDocument();
 expect(screen.getByText('Invalid JSON')).toBeInTheDocument();
});
