// Resolve only the packages needed by upstream testkit in the disposable API checkout.
import {resolve} from 'node:path'
export default {
  resolve:{alias:[
    {find:'@rakazo/api/app',replacement:resolve('apps/api/src/app.ts')},
    {find:/^@rakazo\/(db|core|adapters|contracts)$/,replacement:resolve('packages/$1/src/index.ts')},
  ]},
  test:{setupFiles:['./packages/testkit/src/pin-test-env.ts'],testTimeout:180000,hookTimeout:90000},
}
