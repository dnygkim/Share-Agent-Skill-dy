// 화면 파일의 꼴 — {작업 폴더}/astryx/src/pages/{화면ID}.tsx (상태 시안은 {화면ID}.states.tsx)
// 틀은 맞는 페이지 템플릿에서 가져온다: design_track.py astryx run --ws "{작업 폴더}" -- build "{화면이 하는 일}"
// 표시(data-sb · data-link)는 컴포넌트에 그대로 붙인다 — 내보낸 HTML 의 그 요소에 실린다. data-screen 과 수정 이력은 export 가 넣는다.
import {useState} from 'react';
import {VStack} from '@astryxdesign/core/VStack';
import {HStack} from '@astryxdesign/core/HStack';
import {StackItem} from '@astryxdesign/core/Stack';
import {Card} from '@astryxdesign/core/Card';
import {Heading} from '@astryxdesign/core/Heading';
import {Badge} from '@astryxdesign/core/Badge';
import {Button} from '@astryxdesign/core/Button';
import {TextInput} from '@astryxdesign/core/TextInput';
import {Table, proportional, pixel} from '@astryxdesign/core/Table';
import {Theme} from '@astryxdesign/core/theme';
import {projectTheme} from '../themes/project/projectTheme';
import '../themes/project/theme.css';

type Row = {id: string; date: string; name: string; price: string; status: '배송 중' | '배송 완료'};
// 예시 값은 화면 계약(contract/{화면ID}.md)의 「와이어 글자」에서 옮긴다 — 지어내지 않는다.
const ROWS: Row[] = [
  {id: '20261208-00412', date: '2026.12.08', name: '상품명', price: '86,000원', status: '배송 중'},
  {id: '20261203-00377', date: '2026.12.03', name: '상품명', price: '38,000원', status: '배송 완료'},
];

export default function Page() {
  const [q, setQ] = useState('');
  const rows = ROWS.filter(r => r.name.includes(q) || r.id.includes(q));
  return (
    <Theme theme={projectTheme} mode="light">
      <VStack gap={5} padding={6}>
        <HStack gap={3} vAlign="center">
          <StackItem size="fill">
            <Heading level={1} data-sb="1">주문 내역</Heading>
          </StackItem>
          <StackItem size="static">
            <Button label="1:1 문의" variant="secondary" data-sb="2" data-link="도착 화면ID" />
          </StackItem>
        </HStack>
        <HStack gap={3} vAlign="end">
          <StackItem size="fill">
            <TextInput label="주문 검색" placeholder="상품명 또는 주문번호" value={q} onChange={v => setQ(v)} type="search" hasClear data-sb="3" />
          </StackItem>
          <StackItem size="static">
            <Button label="조회" variant="primary" data-sb="3-1" />
          </StackItem>
        </HStack>
        <Card padding={0} data-sb="4">
          <Table
            data={rows}
            idKey="id"
            hasHover
            columns={[
              {key: 'date', header: '주문일', width: pixel(120)},
              {key: 'id', header: '주문번호', width: pixel(170)},
              {key: 'name', header: '상품', width: proportional(240, {minWidth: 240})},
              {key: 'price', header: '결제 금액', width: pixel(120), align: 'end'},
              {key: 'status', header: '상태', width: pixel(120), renderCell: (r: Row) => <Badge label={r.status} variant={r.status === '배송 중' ? 'info' : 'success'} />},
            ]}
          />
        </Card>
      </VStack>
    </Theme>
  );
}
