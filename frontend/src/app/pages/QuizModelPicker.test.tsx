import {cleanup,fireEvent,render,screen} from '@testing-library/react';
import {QueryClient,QueryClientProvider} from '@tanstack/react-query';
import {afterEach,expect,it,vi} from 'vitest';
import {generationResultsApi} from '../../api/generationResults';
import {QuizModelPicker} from './QuizModelPicker';
afterEach(()=>{cleanup();vi.restoreAllMocks();});
it('explains CPT/SFT on hover and sends the exact selected checkpoint ID',async()=>{
 vi.spyOn(generationResultsApi,'models').mockResolvedValue([{id:'checkpoint-50',label:'SFT checkpoint 50',baseModel:'Qwen3-1.7B',trainingDescription:'CPT27 + SFT native; LoRA rank 8',runtimeModel:'local',runtimeStatus:'AVAILABLE',artifactSha256:'abc'}]);
 const change=vi.fn();render(<QueryClientProvider client={new QueryClient({defaultOptions:{queries:{retry:false}}})}><QuizModelPicker value="base" onChange={change}/></QueryClientProvider>);
 const radio=await screen.findByRole('radio',{name:'SFT checkpoint 50'});fireEvent.click(radio);
 expect(change).toHaveBeenCalledWith('checkpoint-50');
 expect(screen.getByTitle('CPT27 + SFT native; LoRA rank 8')).toBeInTheDocument();
});

it('lists all eight Distillation models and selects their catalog IDs', async () => {
 const variants = Array.from({length: 8}, (_, version) => {
  const id = `Distillation_v${version}`;
  return {id, label: id, baseModel: 'Qwen/Qwen3-1.7B', trainingDescription: id,
   runtimeModel: `distillation:${id}`, runtimeStatus: 'AVAILABLE', artifactSha256: null};
 });
 vi.spyOn(generationResultsApi, 'models').mockResolvedValue(variants);
 const onChange = vi.fn();
 const client = new QueryClient({defaultOptions: {queries: {retry: false}}});
 render(<QueryClientProvider client={client}><QuizModelPicker value="Distillation_v0" onChange={onChange}/></QueryClientProvider>);
 expect(await screen.findAllByRole('radio', {name: /^Distillation_v[0-7]$/})).toHaveLength(8);
 fireEvent.click(screen.getByRole('radio', {name: 'Distillation_v7'}));
 expect(onChange).toHaveBeenCalledWith('Distillation_v7');
});
