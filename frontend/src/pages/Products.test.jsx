import {render,screen} from '@testing-library/react';import {beforeEach,describe,it,expect,vi} from 'vitest';
import api from '../api/client';
import Products from './Products';
vi.mock('../api/client',()=>({default:{get:vi.fn()}}));
describe('Products page',()=>{it('renders product form fields',()=>{render(<Products/>);expect(screen.getByPlaceholderText('SKU')).toBeInTheDocument();expect(screen.getByText('Save product')).toBeInTheDocument();});});
beforeEach(()=>{api.get.mockImplementation(path=>Promise.resolve({data:path==='/api/products'?{items:[],total:0}:[]}));});
